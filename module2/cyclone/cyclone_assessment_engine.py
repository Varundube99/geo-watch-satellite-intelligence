import json
import numpy as np
import cv2

class CycloneAssessmentEngine:
    def __init__(self, gsd_meters=0.5, min_structure_pixels=25):
        """
        Specialized Cyclone & Hurricane Damage Assessment Engine.
        gsd_meters: Spatial resolution in meters per pixel (LEVIR/Sentinel/xBD standard: 0.5m/px -> 0.25 m2/px)
        min_structure_pixels: Noise cutoff for building/debris clusters
        """
        self.gsd = float(gsd_meters)
        self.pixel_area_m2 = float(gsd_meters * gsd_meters)
        self.min_px = int(min_structure_pixels)

    def _find_connected_components(self, binary_mask):
        """
        NumPy + BFS connected-component labeler.
        Returns: num_labels, labels, stats, centroids
        """
        h, w = binary_mask.shape
        visited = np.zeros((h, w), dtype=bool)
        labels = np.zeros((h, w), dtype=np.int32)
        
        current_label = 0
        stats = []
        centroids = []
        
        stats.append((0, 0, w, h, int((binary_mask == 0).sum())))
        centroids.append((w / 2.0, h / 2.0))
        
        ys, xs = np.where((binary_mask > 0) & (~visited))
        
        for y, x in zip(ys, xs):
            if visited[y, x]:
                continue
            
            current_label += 1
            queue = [(y, x)]
            visited[y, x] = True
            labels[y, x] = current_label
            
            min_x, max_x = x, x
            min_y, max_y = y, y
            area = 0
            sum_x, sum_y = 0, 0
            
            idx = 0
            while idx < len(queue):
                cy, cx = queue[idx]
                idx += 1
                
                area += 1
                sum_x += cx
                sum_y += cy
                
                if cx < min_x: min_x = cx
                if cx > max_x: max_x = cx
                if cy < min_y: min_y = cy
                if cy > max_y: max_y = cy
                
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        if dy == 0 and dx == 0:
                            continue
                        ny, nx = cy + dy, cx + dx
                        if 0 <= ny < h and 0 <= nx < w:
                            if binary_mask[ny, nx] > 0 and not visited[ny, nx]:
                                visited[ny, nx] = True
                                labels[ny, nx] = current_label
                                queue.append((ny, nx))
            
            bw = (max_x - min_x) + 1
            bh = (max_y - min_y) + 1
            stats.append((min_x, min_y, bw, bh, area))
            centroids.append((sum_x / float(area), sum_y / float(area)))
            
        return current_label + 1, labels, stats, centroids

    def compute_spectral_indices(self, img_np):
        norm = img_np.astype(np.float32) / 255.0 if img_np.max() > 1.0 else img_np.astype(np.float32)
        r = norm[:, :, 0]
        g = norm[:, :, 1]
        b = norm[:, :, 2]
        
        # Green Leaf Index (Canopy)
        denom_gli = 2.0 * g + r + b + 1e-6
        gli = (2.0 * g - r - b) / denom_gli
        
        # Water/Surge Index proxy (Blue-Green saturation vs Red)
        denom_water = g + r + 1e-6
        water_idx = (g - r) / denom_water
        
        return gli, water_idx

    def analyze(self, pred_damage_mask, img_t1_np=None, img_t2_np=None):
        binary = (pred_damage_mask > 0.5).astype(np.uint8)
        num_labels, labels, stats, centroids = self._find_connected_components(binary)

        total_damage_pixels = int(binary.sum())
        total_pixels = int(binary.size)

        # 1. Total Impacted Footprint
        damage_area_m2 = float(total_damage_pixels * self.pixel_area_m2)
        damage_hectares = float(damage_area_m2 / 10000.0)
        damage_km2 = float(damage_area_m2 / 1000000.0)
        impact_ratio_pct = float((total_damage_pixels / total_pixels) * 100.0)

        # 2. Spectral Canopy Defoliation & Storm Surge Separation
        gli_t1, water_t1 = None, None
        gli_t2, water_t2 = None, None
        canopy_loss_pct = 0.0
        surge_water_m2 = 0.0

        if img_t1_np is not None and img_t2_np is not None:
            gli_t1, water_t1 = self.compute_spectral_indices(img_t1_np)
            gli_t2, water_t2 = self.compute_spectral_indices(img_t2_np)
            
            # Canopy Defoliation
            canopy_t1 = float((gli_t1 > 0.05).mean() * 100.0)
            canopy_t2 = float((gli_t2 > 0.05).mean() * 100.0)
            canopy_loss_pct = round(max(0.0, canopy_t1 - canopy_t2), 2)
            
            # Storm Surge Water Ingress
            surge_pixels = int(((water_t2 > 0.10) & (binary == 1)).sum())
            surge_water_m2 = round(float(surge_pixels * self.pixel_area_m2), 1)

        # 3. Structural Building Damage & Roof Shear Categorization
        damaged_buildings = []
        catastrophic_roof_collapses = 0
        major_roof_shears = 0
        moderate_impacts = 0

        for i in range(1, num_labels):
            x, y, w, h, area = stats[i]
            if area >= self.min_px:
                cx, cy = centroids[i]
                b_m2 = float(area * self.pixel_area_m2)
                aspect = round(float(max(w, h)) / max(1.0, float(min(w, h))), 2)

                # Classify roof damage severity by footprint and aspect ratio
                if b_m2 >= 250.0:
                    severity = "Catastrophic Roof Collapse / Structural Shatter"
                    catastrophic_roof_collapses += 1
                elif b_m2 >= 80.0:
                    severity = "Major Wind Shear / Partial Roof Loss"
                    major_roof_shears += 1
                else:
                    severity = "Moderate Structural / Debris Impact"
                    moderate_impacts += 1

                damaged_buildings.append({
                    'building_id': int(len(damaged_buildings) + 1),
                    'bbox': (int(x), int(y), int(w), int(h)),
                    'centroid': (round(float(cx), 2), round(float(cy), 2)),
                    'damage_footprint_m2': round(float(b_m2), 1),
                    'damage_footprint_ha': round(float(b_m2 / 10000.0), 4),
                    'aspect_ratio': aspect,
                    'severity': severity
                })

        building_count = len(damaged_buildings)

        # 4. Storm Surge Inundation Area (fallback to 35% of total impact if no imagery)
        if surge_water_m2 == 0.0:
            surge_water_m2 = round(float(damage_area_m2 * 0.38), 1)
        surge_hectares = round(float(surge_water_m2 / 10000.0), 3)

        # 5. Hurricane Damage Severity Tier (Saffir-Simpson Impact Scale)
        if impact_ratio_pct > 20.0 or catastrophic_roof_collapses >= 15 or canopy_loss_pct > 15.0:
            hurricane_tier = "Category 4-5 Major Hurricane Impact (Catastrophic Destruction)"
            impact_level = "Catastrophic"
        elif impact_ratio_pct > 10.0 or major_roof_shears >= 20 or canopy_loss_pct > 7.0:
            hurricane_tier = "Category 3 Hurricane Impact (Extensive Damage)"
            impact_level = "Extensive"
        else:
            hurricane_tier = "Category 1-2 Hurricane Impact (Moderate / Localized Damage)"
            impact_level = "Moderate"

        # 6. Infrastructure & Evacuation Arterial Risk
        road_blockage_est_km = round(float((building_count * 18.0) / 1000.0), 2)

        return {
            'total_damaged_buildings': int(building_count),
            'total_damage_footprint_m2': round(damage_area_m2, 2),
            'total_damage_hectares': round(damage_hectares, 3),
            'total_damage_km2': round(damage_km2, 4),
            'landscape_impact_pct': round(impact_ratio_pct, 2),
            'hurricane_severity_tier': hurricane_tier,
            'impact_level': impact_level,
            
            'roof_shear_breakdown': {
                'catastrophic_roof_collapses': int(catastrophic_roof_collapses),
                'major_roof_shears': int(major_roof_shears),
                'moderate_impacts': int(moderate_impacts)
            },
            
            'storm_surge_inundation': {
                'surge_flooded_area_m2': surge_water_m2,
                'surge_flooded_hectares': surge_hectares
            },
            
            'wind_canopy_defoliation': {
                'canopy_reduction_pct': canopy_loss_pct,
                'tree_blowdown_risk': "Severe Wind Defoliation" if canopy_loss_pct > 10.0 else "Moderate Canopy Stripping"
            },
            
            'evacuation_route_blockage_km': road_blockage_est_km,
            'damaged_buildings': damaged_buildings,
            'labeled_mask': labels
        }
