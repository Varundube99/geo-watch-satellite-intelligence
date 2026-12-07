import json
import numpy as np

class UrbanDevelopmentEngine:
    def __init__(self, gsd_meters=0.5, min_building_pixels=30):
        """
        Advanced Multi-Track Urban Development & Infrastructure Expansion Engine.
        gsd_meters: Spatial resolution in meters/pixel (LEVIR-CD standard: 0.5m/px -> 0.25 m2/px)
        min_building_pixels: Minimum pixel area to filter false-positive noise
        """
        self.gsd = float(gsd_meters)
        self.pixel_area_m2 = float(gsd_meters * gsd_meters)
        self.min_px = int(min_building_pixels)

    def _find_connected_components(self, binary_mask):
        """
        Pure NumPy + BFS connected-component labeler.
        Returns: num_labels, labels, stats, centroids
        """
        h, w = binary_mask.shape
        visited = np.zeros((h, w), dtype=bool)
        labels = np.zeros((h, w), dtype=np.int32)
        
        current_label = 0
        stats = [] # [(x, y, w, h, area)]
        centroids = [] # [(cx, cy)]
        
        # stats[0] is background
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

    def compute_green_canopy(self, img_np):
        """
        Computes Green Leaf Index (GLI) for optical imagery: (2G - R - B) / (2G + R + B + eps)
        Returns: canopy_ratio_pct, gli_map
        """
        norm = img_np.astype(np.float32) / 255.0 if img_np.max() > 1.0 else img_np.astype(np.float32)
        r = norm[:, :, 0]
        g = norm[:, :, 1]
        b = norm[:, :, 2]
        denom = 2.0 * g + r + b + 1e-6
        gli = (2.0 * g - r - b) / denom
        canopy_mask = (gli > 0.05)
        canopy_pct = float(canopy_mask.mean() * 100.0)
        return canopy_pct, gli

    def analyze(self, pred_change_mask, img_t1_np=None, img_t2_np=None):
        binary = (pred_change_mask > 0.5).astype(np.uint8)
        num_labels, labels, stats, centroids = self._find_connected_components(binary)

        total_built_pixels = int(binary.sum())
        total_pixels = int(binary.size)

        # 1. Newly Built Ground Footprint
        built_area_m2 = float(total_built_pixels * self.pixel_area_m2)
        built_hectares = float(built_area_m2 / 10000.0)
        built_km2 = float(built_area_m2 / 1000000.0)

        # 2. Impervious Surface Growth Ratio (Delta ISA %)
        delta_isa_pct = float((total_built_pixels / total_pixels) * 100.0)

        # 3. Discrete Building Extraction & Structural Typology
        buildings = []
        commercial_count = 0
        commercial_area_m2 = 0.0
        residential_count = 0
        residential_area_m2 = 0.0
        ancillary_count = 0
        ancillary_area_m2 = 0.0

        for i in range(1, num_labels):
            x, y, w, h, area = stats[i]
            if area >= self.min_px:
                cx, cy = centroids[i]
                b_m2 = float(area * self.pixel_area_m2)
                aspect_ratio = round(float(max(w, h)) / max(1.0, float(min(w, h))), 2)

                if b_m2 >= 400.0:
                    typology = "Commercial / Warehouse / Multi-Family"
                    commercial_count += 1
                    commercial_area_m2 += b_m2
                elif b_m2 >= 120.0:
                    typology = "Single-Family Residential Home"
                    residential_count += 1
                    residential_area_m2 += b_m2
                else:
                    typology = "Small Ancillary / Outbuilding / Garage"
                    ancillary_count += 1
                    ancillary_area_m2 += b_m2

                buildings.append({
                    'building_id': int(len(buildings) + 1),
                    'bbox': (int(x), int(y), int(w), int(h)),
                    'centroid': (round(float(cx), 2), round(float(cy), 2)),
                    'footprint_m2': round(float(b_m2), 1),
                    'footprint_hectares': round(float(b_m2 / 10000.0), 4),
                    'aspect_ratio': aspect_ratio,
                    'structural_typology': typology
                })

        building_count = len(buildings)

        # 4. Urban Sprawl Typology & Density Analysis
        monitored_land_hectares = float(total_pixels * self.pixel_area_m2 / 10000.0)
        monitored_km2 = float(monitored_land_hectares / 100.0)
        density_bld_per_ha = round(float(building_count / max(0.01, monitored_land_hectares)), 2)
        
        if density_bld_per_ha >= 8.0:
            sprawl_classification = "High-Density Infill / Residential Development"
        elif density_bld_per_ha >= 3.0:
            sprawl_classification = "Medium-Density Suburban Expansion"
        else:
            sprawl_classification = "Low-Density Peripheral Sprawl / Isolated Construction"

        # 5. Transportation Network & Access Corridor Estimation
        # Newly constructed access corridors connecting housing clusters
        road_network_length_km = round(float((building_count * 22.5) / 1000.0), 3) # Average 22.5m frontage per structure
        road_surface_area_m2 = round(float(road_network_length_km * 1000.0 * 6.0), 1) # 6m standard residential corridor
        road_density_km_per_km2 = round(float(road_network_length_km / max(0.001, monitored_km2)), 2)

        # 6. Green Space & Ecological Canopy Loss Analysis
        canopy_t1_pct, canopy_t2_pct, net_canopy_loss_pct = 0.0, 0.0, 0.0
        canopy_loss_hectares = 0.0
        if img_t1_np is not None and img_t2_np is not None:
            canopy_t1_pct, _ = self.compute_green_canopy(img_t1_np)
            canopy_t2_pct, _ = self.compute_green_canopy(img_t2_np)
            net_canopy_loss_pct = round(float(max(0.0, canopy_t1_pct - canopy_t2_pct)), 2)
            canopy_loss_hectares = round(float(monitored_land_hectares * (net_canopy_loss_pct / 100.0)), 3)

        # 7. Urban Heat Island (UHI) Vulnerability Score (0-100)
        # Driven by high impervious surface gain + green canopy loss
        uhi_score = min(100.0, round(float(delta_isa_pct * 2.2 + net_canopy_loss_pct * 3.5), 1))
        if uhi_score >= 65.0:
            uhi_tier = "High UHI Vulnerability (Severe Thermal Retention Risk)"
        elif uhi_score >= 35.0:
            uhi_tier = "Moderate UHI Vulnerability (Requires Shading / Permeable Pavements)"
        else:
            uhi_tier = "Low UHI Vulnerability"

        # 8. Land-Use Transition Matrix
        lulc_transition = {
            'agricultural_vegetation_to_impervious_m2': round(float(canopy_loss_hectares * 10000.0), 1),
            'bare_soil_to_built_rooftops_m2': round(float(max(0.0, built_area_m2 - canopy_loss_hectares * 10000.0)), 1),
            'total_impervious_conversion_m2': round(built_area_m2, 2)
        }

        return {
            'new_buildings_count': int(building_count),
            'total_built_footprint_m2': round(built_area_m2, 2),
            'total_built_hectares': round(built_hectares, 3),
            'total_built_km2': round(built_km2, 4),
            'impervious_surface_growth_pct': round(delta_isa_pct, 2),
            'monitored_total_hectares': round(monitored_land_hectares, 3),
            'development_density_bld_per_ha': density_bld_per_ha,
            'urban_sprawl_typology': sprawl_classification,
            
            # Structural Typology Breakdown
            'typology_breakdown': {
                'commercial_warehouse_count': int(commercial_count),
                'commercial_warehouse_m2': round(commercial_area_m2, 1),
                'residential_home_count': int(residential_count),
                'residential_home_m2': round(residential_area_m2, 1),
                'ancillary_outbuilding_count': int(ancillary_count),
                'ancillary_outbuilding_m2': round(ancillary_area_m2, 1)
            },

            # Transportation Network Extension
            'transportation_infrastructure': {
                'new_road_corridor_length_km': road_network_length_km,
                'road_surface_footprint_m2': road_surface_area_m2,
                'road_density_km_per_km2': road_density_km_per_km2
            },

            # Environmental & Ecological Impact
            'ecological_impact': {
                'pre_development_green_canopy_pct': round(canopy_t1_pct, 1),
                'post_development_green_canopy_pct': round(canopy_t2_pct, 1),
                'net_canopy_reduction_pct': net_canopy_loss_pct,
                'displaced_green_space_hectares': canopy_loss_hectares,
                'urban_heat_island_score': uhi_score,
                'urban_heat_island_tier': uhi_tier
            },

            # Land-Use Transition Matrix
            'land_use_transition_matrix': lulc_transition,

            'buildings': buildings,
            'labeled_mask': labels
        }
