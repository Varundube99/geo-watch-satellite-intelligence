"""
HR-SemiCDNet: High-Resolution Semi-Supervised Change Detection Network
Pure PyTorch implementation matched to checkpoint weights (22,267,598 parameters).
"""

import os
import gc
import json
import base64
import ctypes
import urllib.request
from collections import OrderedDict
import numpy as np
import cv2

def _malloc_trim():
    """Returns freed heap pages to the OS on glibc Linux (e.g. Render 512MB container)."""
    if os.name == "posix":
        try:
            ctypes.CDLL("libc.so.6").malloc_trim(0)
        except Exception:
            pass

try:
    import torch
    import torch.nn as nn
    if os.environ.get("RENDER"):
        try:
            torch.set_num_threads(1)
        except Exception:
            pass
except ImportError:
    torch = None
    nn = None

if torch is not None:
    class BasicBlock(nn.Module):
        expansion = 1
        def __init__(self, inplanes, planes, stride=1, downsample=None):
            super().__init__()
            self.conv1 = nn.Conv2d(inplanes, planes, kernel_size=3, stride=stride, padding=1, bias=False)
            self.bn1 = nn.BatchNorm2d(planes)
            self.relu = nn.ReLU(inplace=True)
            self.conv2 = nn.Conv2d(planes, planes, kernel_size=3, stride=1, padding=1, bias=False)
            self.bn2 = nn.BatchNorm2d(planes)
            self.downsample = downsample
            self.stride = stride

        def forward(self, x):
            identity = x
            out = self.relu(self.bn1(self.conv1(x)))
            out = self.bn2(self.conv2(out))
            if self.downsample is not None:
                identity = self.downsample(x)
            out += identity
            return self.relu(out)

    class ChannelAttention(nn.Module):
        def __init__(self, in_planes, ratio=16):
            super().__init__()
            self.avg_pool = nn.AdaptiveAvgPool2d(1)
            self.max_pool = nn.AdaptiveMaxPool2d(1)
            reduced = max(4, in_planes // ratio)
            self.fc1 = nn.Conv2d(in_planes, reduced, 1, bias=False)
            self.relu = nn.ReLU(inplace=True)
            self.fc2 = nn.Conv2d(reduced, in_planes, 1, bias=False)
            self.sigmoid = nn.Sigmoid()

        def forward(self, x):
            avg_out = self.fc2(self.relu(self.fc1(self.avg_pool(x))))
            max_out = self.fc2(self.relu(self.fc1(self.max_pool(x))))
            return self.sigmoid(avg_out + max_out)

    class SpatialAttention(nn.Module):
        def __init__(self, kernel_size=7):
            super().__init__()
            self.conv = nn.Conv2d(2, 1, kernel_size, padding=kernel_size//2, bias=False)
            self.sigmoid = nn.Sigmoid()

        def forward(self, x):
            avg_out = torch.mean(x, dim=1, keepdim=True)
            max_out, _ = torch.max(x, dim=1, keepdim=True)
            return self.sigmoid(self.conv(torch.cat([avg_out, max_out], dim=1)))

    class TemporalDifferenceAttentionFusion(nn.Module):
        def __init__(self, in_channels):
            super().__init__()
            self.reduce = nn.Sequential(
                nn.Conv2d(in_channels * 3, in_channels, kernel_size=3, padding=1, bias=False),
                nn.BatchNorm2d(in_channels),
                nn.ReLU(inplace=True)
            )
            self.ca = ChannelAttention(in_channels)
            self.sa = SpatialAttention()

        def forward(self, f1, f2):
            diff = torch.abs(f1 - f2)
            cat = torch.cat([f1, f2, diff], dim=1)
            del diff
            feat = self.reduce(cat)
            del cat
            feat = feat * self.ca(feat)
            feat = feat * self.sa(feat)
            return feat

    class HighResSiameseEncoder(nn.Module):
        def __init__(self):
            super().__init__()
            self.stem_stride1 = nn.Sequential(
                nn.Conv2d(3, 32, kernel_size=3, padding=1, bias=False),
                nn.BatchNorm2d(32),
                nn.ReLU(inplace=True),
                nn.Conv2d(32, 32, kernel_size=3, padding=1, bias=False),
                nn.BatchNorm2d(32),
                nn.ReLU(inplace=True)
            )
            self.conv1 = nn.Conv2d(3, 64, kernel_size=7, stride=2, padding=3, bias=False)
            self.bn1 = nn.BatchNorm2d(64)
            self.relu = nn.ReLU(inplace=True)
            self.maxpool = nn.MaxPool2d(kernel_size=3, stride=2, padding=1)
            
            self.inplanes = 64
            self.layer1 = self._make_layer(BasicBlock, 64, 2, stride=1)
            self.layer2 = self._make_layer(BasicBlock, 128, 2, stride=2)
            self.layer3 = self._make_layer(BasicBlock, 256, 2, stride=2)
            self.layer4 = self._make_layer(BasicBlock, 512, 2, stride=2)

        def _make_layer(self, block, planes, blocks, stride=1):
            downsample = None
            if stride != 1 or self.inplanes != planes * block.expansion:
                downsample = nn.Sequential(
                    nn.Conv2d(self.inplanes, planes * block.expansion, kernel_size=1, stride=stride, bias=False),
                    nn.BatchNorm2d(planes * block.expansion),
                )
            layers = []
            layers.append(block(self.inplanes, planes, stride, downsample))
            self.inplanes = planes * block.expansion
            for _ in range(1, blocks):
                layers.append(block(self.inplanes, planes))
            return nn.Sequential(*layers)

        def forward(self, x):
            s1 = self.stem_stride1(x)
            x_stem = self.relu(self.bn1(self.conv1(x)))
            x_mp = self.maxpool(x_stem)
            c1 = self.layer1(x_mp)
            c2 = self.layer2(c1)
            c3 = self.layer3(c2)
            c4 = self.layer4(c3)
            return s1, x_stem, c1, c2, c3, c4

    class HighResMultiscaleDecoder(nn.Module):
        def __init__(self):
            super().__init__()
            self.up4 = nn.Sequential(
                nn.ConvTranspose2d(512, 256, kernel_size=2, stride=2),
                nn.BatchNorm2d(256),
                nn.ReLU(inplace=True)
            )
            self.conv3 = nn.Sequential(
                nn.Conv2d(256 + 256, 128, kernel_size=3, padding=1, bias=False),
                nn.BatchNorm2d(128),
                nn.ReLU(inplace=True)
            )
            self.up3 = nn.Sequential(
                nn.ConvTranspose2d(128, 128, kernel_size=2, stride=2),
                nn.BatchNorm2d(128),
                nn.ReLU(inplace=True)
            )
            self.conv2 = nn.Sequential(
                nn.Conv2d(128 + 128, 64, kernel_size=3, padding=1, bias=False),
                nn.BatchNorm2d(64),
                nn.ReLU(inplace=True)
            )
            self.up2 = nn.Sequential(
                nn.ConvTranspose2d(64, 64, kernel_size=2, stride=2),
                nn.BatchNorm2d(64),
                nn.ReLU(inplace=True)
            )
            self.conv1 = nn.Sequential(
                nn.Conv2d(64 + 64, 64, kernel_size=3, padding=1, bias=False),
                nn.BatchNorm2d(64),
                nn.ReLU(inplace=True)
            )
            self.up1 = nn.Sequential(
                nn.ConvTranspose2d(64, 64, kernel_size=2, stride=2),
                nn.BatchNorm2d(64),
                nn.ReLU(inplace=True)
            )
            self.conv_stem = nn.Sequential(
                nn.Conv2d(64 + 64, 32, kernel_size=3, padding=1, bias=False),
                nn.BatchNorm2d(32),
                nn.ReLU(inplace=True)
            )
            self.up0 = nn.Sequential(
                nn.ConvTranspose2d(32, 32, kernel_size=2, stride=2),
                nn.BatchNorm2d(32),
                nn.ReLU(inplace=True)
            )
            self.conv_full = nn.Sequential(
                nn.Conv2d(32 + 32, 32, kernel_size=3, padding=1, bias=False),
                nn.BatchNorm2d(32),
                nn.ReLU(inplace=True)
            )
            self.head_mask = nn.Conv2d(32, 1, kernel_size=1)
            self.head_edge = nn.Conv2d(32, 1, kernel_size=1)

        def forward(self, m_s1, m_stem, m1, m2, m3, m4):
            x = self.conv3(torch.cat([self.up4(m4), m3], dim=1)); del m3, m4
            x = self.conv2(torch.cat([self.up3(x), m2], dim=1)); del m2
            x = self.conv1(torch.cat([self.up2(x), m1], dim=1)); del m1
            x = self.conv_stem(torch.cat([self.up1(x), m_stem], dim=1)); del m_stem
            features = self.conv_full(torch.cat([self.up0(x), m_s1], dim=1)); del x, m_s1
            mask_logits = self.head_mask(features)
            edge_logits = self.head_edge(features)
            del features
            return mask_logits, edge_logits

    class HRSemiCDNet(nn.Module):
        def __init__(self):
            super().__init__()
            self.encoder = HighResSiameseEncoder()
            self.fuse_s1 = TemporalDifferenceAttentionFusion(32)
            self.fuse_stem = TemporalDifferenceAttentionFusion(64)
            self.fuse1 = TemporalDifferenceAttentionFusion(64)
            self.fuse2 = TemporalDifferenceAttentionFusion(128)
            self.fuse3 = TemporalDifferenceAttentionFusion(256)
            self.fuse4 = TemporalDifferenceAttentionFusion(512)
            self.decoder = HighResMultiscaleDecoder()

        def forward(self, t1, t2):
            s1_1, stem_1, f1_1, f1_2, f1_3, f1_4 = self.encoder(t1)
            s1_2, stem_2, f2_1, f2_2, f2_3, f2_4 = self.encoder(t2)
            m_s1 = self.fuse_s1(s1_1, s1_2); del s1_1, s1_2
            m_stem = self.fuse_stem(stem_1, stem_2); del stem_1, stem_2
            m1 = self.fuse1(f1_1, f2_1); del f1_1, f2_1
            m2 = self.fuse2(f1_2, f2_2); del f1_2, f2_2
            m3 = self.fuse3(f1_3, f2_3); del f1_3, f2_3
            m4 = self.fuse4(f1_4, f2_4); del f1_4, f2_4
            return self.decoder(m_s1, m_stem, m1, m2, m3, m4)

_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

DOMAIN_CHECKPOINTS = {
    'urban':       os.path.join(_PROJECT_ROOT, 'module1', 'model', 'best_hr_semicd_10percent_model.pth'),
    'earthquake':  os.path.join(_PROJECT_ROOT, 'module2', 'earthquake', 'model', 'best_earthquake_damage_model.pth'),
    'flood':       os.path.join(_PROJECT_ROOT, 'module2', 'flood', 'model', 'best_flood_detection_model.pth'),
    'cyclone':     os.path.join(_PROJECT_ROOT, 'module2', 'cyclone', 'model', 'best_cyclone_damage_model.pth'),
    'wildfire':    os.path.join(_PROJECT_ROOT, 'module2', 'wildfire', 'model', 'best_wildfire_damage_model.pth'),
    'agriculture': os.path.join(_PROJECT_ROOT, 'module3', 'agriculture', 'model', 'best_agriculture_model.pth'),
}

_MODEL_CACHE = OrderedDict()
_DEFAULT_CACHE_LIMIT = 1 if os.environ.get("RENDER") else 2
MAX_CACHED_MODELS = max(1, int(os.environ.get("MAX_CACHED_MODELS", _DEFAULT_CACHE_LIMIT)))

def resolve_domain_key(domain=None):
    d = (domain or 'urban').lower().strip()
    if 'flood' in d or 'inundat' in d:
        return 'flood'
    if 'earthquake' in d or 'seismic' in d:
        return 'earthquake'
    if 'cyclone' in d or 'hurricane' in d or 'wind' in d:
        return 'cyclone'
    if 'wildfire' in d or 'fire' in d or 'burn' in d:
        return 'wildfire'
    if 'agri' in d or 'farm' in d or 'crop' in d:
        return 'agriculture'
    return 'urban'

def _ensure_checkpoint_file(checkpoint_path):
    """Returns local checkpoint_path, downloading on-demand from HF_MODEL_REPO if absent."""
    if os.path.exists(checkpoint_path):
        return checkpoint_path

    hf_repo = os.environ.get("HF_MODEL_REPO", "").strip()
    if not hf_repo and os.environ.get("RENDER"):
        hf_repo = "dubevarun/hr-semicdnet-weights"
    if not hf_repo:
        return None

    filename = os.path.basename(checkpoint_path)
    target_path = checkpoint_path
    if os.environ.get("RENDER"):
        tmp_dir = "/tmp/geosatellite_weights"
        os.makedirs(tmp_dir, exist_ok=True)
        target_path = os.path.join(tmp_dir, filename)
        if os.path.exists(target_path):
            return target_path
    else:
        os.makedirs(os.path.dirname(checkpoint_path), exist_ok=True)

    print(f"[HR-SemiCDNet] Fetching {filename} from Hugging Face Hub ({hf_repo})...")
    tmp_dl = target_path + ".part"
    try:
        url = f"https://huggingface.co/{hf_repo}/resolve/main/{filename}"
        urllib.request.urlretrieve(url, tmp_dl)
        os.replace(tmp_dl, target_path)
        return target_path
    except Exception as dl_err:
        if os.path.exists(tmp_dl):
            try:
                os.remove(tmp_dl)
            except Exception:
                pass
        try:
            from huggingface_hub import hf_hub_download
            return hf_hub_download(repo_id=hf_repo, filename=filename)
        except Exception as e:
            print(f"[HR-SemiCDNet] Failed to fetch {filename} from HF Hub: {dl_err} / {e}")
            return None

def get_hr_semicd_model(checkpoint_path=None, domain='urban', device='cpu'):
    """
    Bounded LRU multi-domain loader for HR-SemiCDNet checkpoints.
    Supports on-demand Hugging Face Hub downloads + mmap loading to minimize RAM.
    """
    if torch is None:
        return None
    domain_key = resolve_domain_key(domain)
    if checkpoint_path is None:
        checkpoint_path = DOMAIN_CHECKPOINTS.get(domain_key, DOMAIN_CHECKPOINTS['urban'])

    cache_key = (os.path.abspath(checkpoint_path), str(device))
    if cache_key in _MODEL_CACHE:
        _MODEL_CACHE.move_to_end(cache_key)
        return _MODEL_CACHE[cache_key]

    resolved_path = _ensure_checkpoint_file(checkpoint_path)
    if not resolved_path:
        fallback_path = DOMAIN_CHECKPOINTS['urban']
        resolved_path = _ensure_checkpoint_file(fallback_path)
        if not resolved_path:
            return None
        cache_key = (os.path.abspath(fallback_path), str(device))
        if cache_key in _MODEL_CACHE:
            _MODEL_CACHE.move_to_end(cache_key)
            return _MODEL_CACHE[cache_key]

    try:
        while len(_MODEL_CACHE) >= MAX_CACHED_MODELS:
            _MODEL_CACHE.popitem(last=False)
            gc.collect()
            _malloc_trim()

        model = HRSemiCDNet()
        try:
            ckpt = torch.load(resolved_path, map_location=device, weights_only=True, mmap=True)
        except Exception:
            ckpt = torch.load(resolved_path, map_location=device, weights_only=False)
        model.load_state_dict(ckpt)
        del ckpt
        model.eval()
        _MODEL_CACHE[cache_key] = model
        gc.collect()
        _malloc_trim()
        print(f"[HR-SemiCDNet] Loaded [{domain_key.upper()}] weights from {os.path.basename(resolved_path)} (22,267,598 params)")
        return model
    except Exception as e:
        print(f"[HR-SemiCDNet] Warning: Failed to load checkpoint {checkpoint_path}: {e}")
        return None

def get_checkpoint_name(domain='urban'):
    key = resolve_domain_key(domain)
    path = DOMAIN_CHECKPOINTS.get(key, DOMAIN_CHECKPOINTS['urban'])
    return os.path.basename(path)

DOMAIN_THRESHOLDS = {
    'urban':       0.50,
    'agriculture': 0.50,
    'earthquake':  0.20,
    'cyclone':     0.20,
    'wildfire':    0.12,
    'flood':       0.08,
}

def _encode_rgb_png_b64(img_np):
    ok, buf = cv2.imencode('.png', cv2.cvtColor(img_np, cv2.COLOR_RGB2BGR))
    if not ok:
        raise RuntimeError("PNG encode failed")
    return "data:image/png;base64," + base64.b64encode(buf.tobytes()).decode("utf-8")

def _predict_remote_mask(t1_512, t2_512, domain_key, threshold, remote_url):
    endpoint = remote_url.rstrip('/') + "/api/predict-mask"
    payload = json.dumps({
        "t1_base64": _encode_rgb_png_b64(t1_512),
        "t2_base64": _encode_rgb_png_b64(t2_512),
        "domain": domain_key,
        "threshold": threshold,
    }).encode("utf-8")
    req = urllib.request.Request(
        endpoint,
        data=payload,
        headers={"Content-Type": "application/json", "User-Agent": "GeoSatellite-Gateway/2.4"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=65) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    raw = base64.b64decode(data["mask_base64"].split(",")[-1])
    arr = np.frombuffer(raw, dtype=np.uint8)
    decoded = cv2.imdecode(arr, cv2.IMREAD_GRAYSCALE)
    if decoded is None:
        raise RuntimeError("Invalid mask PNG returned from remote inference server")
    if decoded.shape[:2] != (512, 512):
        decoded = cv2.resize(decoded, (512, 512), interpolation=cv2.INTER_NEAREST)
    binary_mask = (decoded > 127).astype(np.uint8)
    return binary_mask, binary_mask.astype(np.float32)

def predict_deep_change_mask(t1_np, t2_np, domain='urban', threshold=None, device='cpu', allow_remote=True):
    """
    Runs domain-specific HR-SemiCDNet deep inference on two RGB numpy images.
    When REMOTE_INFERENCE_URL is set and allow_remote=True, delegates neural inference
    to the Hugging Face Space endpoint so lightweight hosts need zero PyTorch RAM.
    Returns:
      t1_512, t2_512, binary_mask (uint8, 0 or 1), probability_map (float32 [0, 1])
    """
    domain_key = resolve_domain_key(domain)
    if threshold is None:
        threshold = DOMAIN_THRESHOLDS.get(domain_key, 0.5)

    t1_512 = cv2.resize(t1_np, (512, 512))
    t2_512 = cv2.resize(t2_np, (512, 512))

    remote_url = os.environ.get("REMOTE_INFERENCE_URL", "").strip()
    if allow_remote and remote_url:
        try:
            binary_mask, prob_map = _predict_remote_mask(t1_512, t2_512, domain_key, threshold, remote_url)
            return t1_512, t2_512, binary_mask, prob_map
        except Exception as e:
            print(f"[HR-SemiCDNet] Remote inference error ({remote_url}): {e}")

    model = get_hr_semicd_model(domain=domain_key, device=device)
    if model is None:
        # Fallback to morphological spectral diff if model weights not present
        diff = cv2.absdiff(t1_512, t2_512)
        gray_diff = cv2.cvtColor(diff, cv2.COLOR_RGB2GRAY)
        _, thresh = cv2.threshold(gray_diff, 35, 255, cv2.THRESH_BINARY)
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
        cleaned = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel)
        cleaned = cv2.morphologyEx(cleaned, cv2.MORPH_CLOSE, kernel)
        prob_map = cleaned.astype(np.float32) / 255.0
        return t1_512, t2_512, (cleaned > 0).astype(np.uint8), prob_map
        
    infer_size = int(os.environ.get("INFER_SIZE", "256" if os.environ.get("RENDER") else "512"))
    t1_in = t1_512 if infer_size == 512 else cv2.resize(t1_512, (infer_size, infer_size))
    t2_in = t2_512 if infer_size == 512 else cv2.resize(t2_512, (infer_size, infer_size))

    mean = np.array([0.485, 0.456, 0.406], dtype=np.float32)
    std = np.array([0.229, 0.224, 0.225], dtype=np.float32)

    t1_norm = ((t1_in.astype(np.float32) / 255.0) - mean) / std
    t2_norm = ((t2_in.astype(np.float32) / 255.0) - mean) / std
    del t1_in, t2_in

    t1_t = torch.from_numpy(t1_norm).permute(2, 0, 1).unsqueeze(0).contiguous().to(device)
    t2_t = torch.from_numpy(t2_norm).permute(2, 0, 1).unsqueeze(0).contiguous().to(device)
    del t1_norm, t2_norm

    with torch.inference_mode():
        mask_logits, _ = model(t1_t, t2_t)
        prob = torch.sigmoid(mask_logits).squeeze().cpu().numpy().astype(np.float32)
        del mask_logits
    del t1_t, t2_t

    if prob.shape[:2] != (512, 512):
        prob = cv2.resize(prob, (512, 512), interpolation=cv2.INTER_LINEAR)
    binary_mask = (prob >= threshold).astype(np.uint8)

    if os.environ.get("RENDER"):
        gc.collect()
        _malloc_trim()

    return t1_512, t2_512, binary_mask, prob
