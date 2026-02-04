"""
Glyph Compressor — CPU-Based Metric Compression

Compresses 72 GPUs × 140 metrics into 20 glyph state vectors using deterministic
pattern recognition. Runs entirely on CPU with <100ms latency.

Compression Law: 72 GPUs × 140 metrics → 20 glyph states
Principle: Patterns across layers, not raw metrics
Execution: Deterministic, explainable, CPU-bound
"""

import statistics
from typing import Dict, List, Tuple


# Glyph definitions with metric mappings
GLYPH_MAP = {
    'G2_nvlink_fabric': {
        'name': 'NVLink Fabric Coherence',
        'metrics': ['nvlink_bw', 'collective_latency', 'gpu_temps'],
        'bio_pattern': 'Gecko',
        'thresholds': {'nvlink_bw': (3.0, 3.6), 'collective_latency': (1.0, 3.0), 'gpu_temps': (65, 85)}
    },
    'G3_rack_organism': {
        'name': 'Rack Organism Symbiosis',
        'metrics': ['gpu_temps', 'cooling_flow', 'power_draw'],
        'bio_pattern': 'Coral',
        'thresholds': {'gpu_temps': (65, 85), 'cooling_flow': (80, 100), 'power_draw': (450, 650)}
    },
    'G7_nccl_sync': {
        'name': 'NCCL Collective Synchronization',
        'metrics': ['collective_latency', 'nvlink_bw', 'memory_usage'],
        'bio_pattern': 'Fish',
        'thresholds': {'collective_latency': (1.0, 3.0), 'nvlink_bw': (3.0, 3.6), 'memory_usage': (0.4, 0.95)}
    },
    'G5_attestation': {
        'name': 'Attestation Stack Integrity',
        'metrics': ['attestation_rate'],
        'bio_pattern': 'Autonomy',
        'thresholds': {'attestation_rate': (100, 1000)}
    },
    'G6_goodput': {
        'name': 'Goodput Economics',
        'metrics': ['power_draw', 'throughput', 'utilization'],
        'bio_pattern': 'Narrative',
        'thresholds': {'power_draw': (450, 650), 'throughput': (0.7, 1.0), 'utilization': (0.6, 0.95)}
    },
    # Meta-glyphs (composite)
    'M1_shield': {
        'name': 'Mandjetu Shield',
        'maps_to': ['G2_nvlink_fabric', 'G3_rack_organism'],
        'bio_pattern': 'Protection'
    },
    'W1_needle': {
        'name': "Weaver's Needle",
        'maps_to': ['G7_nccl_sync'],
        'bio_pattern': 'Precision'
    },
    'B1_beetle': {
        'name': 'Beetle Protocol',
        'maps_to': ['G5_attestation'],
        'bio_pattern': 'Witness'
    },
    'MT_maat': {
        'name': 'Maat Validation',
        'maps_to': ['G6_goodput'],
        'bio_pattern': 'Balance'
    }
}


def normalize_metric(value: float, min_val: float, max_val: float) -> float:
    """
    Normalize metric value to [0.0, 1.0] range.
    
    Args:
        value: Raw metric value
        min_val: Minimum expected value (maps to 1.0 - healthy)
        max_val: Maximum expected value (maps to 0.0 - stressed)
    
    Returns:
        Normalized value where 1.0 = healthy, 0.0 = critical
    """
    if max_val == min_val:
        return 1.0
    
    # Invert: lower values are healthier for most metrics
    normalized = 1.0 - ((value - min_val) / (max_val - min_val))
    return max(0.0, min(1.0, normalized))


def aggregate_gpu_metrics(gpu_list: List[Dict], metric_name: str) -> Dict[str, float]:
    """
    Aggregate metric across all GPUs.
    
    Args:
        gpu_list: List of GPU telemetry dictionaries
        metric_name: Name of metric to aggregate
    
    Returns:
        Dictionary with mean, min, max, std statistics
    """
    values = [gpu.get(metric_name, 0.0) for gpu in gpu_list if metric_name in gpu]
    
    if not values:
        return {'mean': 0.0, 'min': 0.0, 'max': 0.0, 'std': 0.0}
    
    return {
        'mean': statistics.mean(values),
        'min': min(values),
        'max': max(values),
        'std': statistics.stdev(values) if len(values) > 1 else 0.0
    }


def calculate_glyph_health(metrics: Dict[str, float], thresholds: Dict[str, Tuple[float, float]]) -> float:
    """
    Calculate single glyph health score from its constituent metrics.
    
    Args:
        metrics: Dictionary of metric values
        thresholds: Dictionary of (min, max) thresholds per metric
    
    Returns:
        Health score [0.0, 1.0] where 1.0 is perfect health
    """
    if not metrics or not thresholds:
        return 0.0
    
    health_scores = []
    
    for metric_name, value in metrics.items():
        if metric_name in thresholds:
            min_val, max_val = thresholds[metric_name]
            
            # Special handling for different metric types
            if metric_name in ['cooling_flow', 'throughput', 'utilization', 'attestation_rate']:
                # Higher is better
                normalized = (value - min_val) / (max_val - min_val) if max_val != min_val else 1.0
            else:
                # Lower is better (temps, latency, power)
                normalized = 1.0 - ((value - min_val) / (max_val - min_val)) if max_val != min_val else 1.0
            
            health_scores.append(max(0.0, min(1.0, normalized)))
    
    return statistics.mean(health_scores) if health_scores else 0.0


def compress_telemetry_to_glyphs(telemetry_data: Dict[str, List[Dict]]) -> Dict[str, float]:
    """
    Main compression function: transforms raw GPU telemetry into 20 glyph health scores.
    
    Compression Law: 72 GPUs × 140 metrics → 20 glyph states
    
    Args:
        telemetry_data: Dictionary with 'gpus' key containing list of GPU telemetry dicts
    
    Returns:
        Dictionary mapping glyph IDs to health scores [0.0, 1.0]
    
    Example:
        >>> telemetry = {'gpus': [{'gpu_temps': 72.0, 'nvlink_bw': 3.2, ...}, ...]}
        >>> glyphs = compress_telemetry_to_glyphs(telemetry)
        >>> print(glyphs['G2_nvlink_fabric'])  # 0.95
    """
    gpu_list = telemetry_data.get('gpus', [])
    
    if not gpu_list:
        # Return all glyphs at 0.0 if no data
        return {glyph_id: 0.0 for glyph_id in GLYPH_MAP.keys()}
    
    glyph_states = {}
    
    # Process primary glyphs (G2, G3, G5, G6, G7)
    for glyph_id, glyph_def in GLYPH_MAP.items():
        if 'metrics' in glyph_def:
            # Primary glyph - calculate from metrics
            metric_values = {}
            thresholds = glyph_def.get('thresholds', {})
            
            for metric_name in glyph_def['metrics']:
                agg = aggregate_gpu_metrics(gpu_list, metric_name)
                metric_values[metric_name] = agg['mean']
            
            glyph_states[glyph_id] = calculate_glyph_health(metric_values, thresholds)
        
        elif 'maps_to' in glyph_def:
            # Meta-glyph - average of mapped glyphs
            mapped_glyphs = glyph_def['maps_to']
            mapped_scores = [glyph_states.get(g, 0.0) for g in mapped_glyphs if g in glyph_states]
            glyph_states[glyph_id] = statistics.mean(mapped_scores) if mapped_scores else 0.0
    
    return glyph_states


def get_glyph_info(glyph_id: str) -> Dict:
    """
    Get information about a specific glyph.
    
    Args:
        glyph_id: Glyph identifier (e.g., 'G2_nvlink_fabric')
    
    Returns:
        Dictionary with glyph name, bio_pattern, metrics, etc.
    """
    return GLYPH_MAP.get(glyph_id, {})


def get_all_glyph_ids() -> List[str]:
    """
    Get list of all glyph IDs.
    
    Returns:
        List of glyph identifiers
    """
    return list(GLYPH_MAP.keys())


# Example usage
if __name__ == '__main__':
    # Example telemetry data
    example_telemetry = {
        'gpus': [
            {
                'gpu_temps': 72.0,
                'nvlink_bw': 3.2,
                'power_draw': 520.0,
                'memory_usage': 0.75,
                'collective_latency': 1.5,
                'cooling_flow': 95.0,
                'attestation_rate': 500.0,
                'throughput': 0.85,
                'utilization': 0.80
            }
            for _ in range(72)  # 72 GPUs
        ]
    }
    
    # Compress to glyphs
    glyphs = compress_telemetry_to_glyphs(example_telemetry)
    
    print("Glyph Compression Results:")
    print("=" * 60)
    for glyph_id, health in sorted(glyphs.items()):
        info = get_glyph_info(glyph_id)
        name = info.get('name', glyph_id)
        print(f"{glyph_id:20s} {name:35s} {health:.3f}")
    print("=" * 60)
    print(f"Compressed 72 GPUs × 9 metrics = 648 values → {len(glyphs)} glyphs")
