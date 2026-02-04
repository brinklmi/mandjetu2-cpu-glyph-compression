"""
Synthetic Telemetry Generator — Realistic GPU Data

Generates realistic 24h telemetry for 72 GPUs at 1Hz with configurable fracture
injection for demo purposes.

Metrics:
- gpu_temps_c: [65, 85] celsius
- nvlink_bw_tbps: [3.0, 3.6] TB/s
- power_draw_w: [450, 650] watts
- memory_usage_ratio: [0.4, 0.95]
- collective_latency_ms: [1.0, 3.0] milliseconds
- cooling_flow_pct: [80, 100] percent
- attestation_rate_eps: [100, 1000] events/sec
"""

import random
import math
from typing import Dict, List


# Metric ranges (min, max)
METRIC_RANGES = {
    'gpu_temps': (65.0, 85.0),
    'nvlink_bw': (3.0, 3.6),
    'power_draw': (450.0, 650.0),
    'memory_usage': (0.4, 0.95),
    'collective_latency': (1.0, 3.0),
    'cooling_flow': (80.0, 100.0),
    'attestation_rate': (100.0, 1000.0),
    'throughput': (0.7, 1.0),
    'utilization': (0.6, 0.95)
}


def generate_baseline_value(metric_name: str, noise_level: float = 0.05) -> float:
    """
    Generate healthy baseline value for a metric.
    
    Args:
        metric_name: Name of metric
        noise_level: Amount of random noise (0.0-1.0)
    
    Returns:
        Baseline value with noise
    """
    min_val, max_val = METRIC_RANGES.get(metric_name, (0.0, 1.0))
    
    # Target healthy range (lower 40% of range for stress metrics, upper 40% for performance metrics)
    if metric_name in ['gpu_temps', 'power_draw', 'collective_latency']:
        # Lower is better
        target = min_val + (max_val - min_val) * 0.3
    else:
        # Higher is better
        target = min_val + (max_val - min_val) * 0.7
    
    # Add noise
    noise = random.gauss(0, (max_val - min_val) * noise_level)
    value = target + noise
    
    return max(min_val, min(max_val, value))


def generate_baseline_telemetry(num_gpus: int = 72, duration_hours: int = 24, 
                                sampling_rate_hz: float = 1.0) -> Dict[str, List[List[float]]]:
    """
    Generate healthy baseline telemetry for specified duration.
    
    Args:
        num_gpus: Number of GPUs (default 72)
        duration_hours: Duration in hours (default 24)
        sampling_rate_hz: Samples per second (default 1.0)
    
    Returns:
        Dictionary with metric names as keys, values are lists of GPU time series
    
    Example:
        >>> telemetry = generate_baseline_telemetry(72, 24, 1)
        >>> print(len(telemetry['gpu_temps']))  # 72 GPUs
        >>> print(len(telemetry['gpu_temps'][0]))  # 86400 samples (24h * 3600s)
    """
    num_samples = int(duration_hours * 3600 * sampling_rate_hz)
    
    telemetry = {}
    
    for metric_name in METRIC_RANGES.keys():
        gpu_series = []
        
        for gpu_id in range(num_gpus):
            # Generate time series for this GPU
            series = []
            
            for sample_idx in range(num_samples):
                # Add daily cycle (sine wave with 24h period)
                hour = (sample_idx / (3600 * sampling_rate_hz)) % 24
                daily_cycle = 0.1 * math.sin(2 * math.pi * hour / 24)
                
                base_value = generate_baseline_value(metric_name, noise_level=0.03)
                
                # Apply daily cycle
                min_val, max_val = METRIC_RANGES[metric_name]
                cycle_offset = daily_cycle * (max_val - min_val)
                value = base_value + cycle_offset
                
                series.append(max(min_val, min(max_val, value)))
            
            gpu_series.append(series)
        
        telemetry[metric_name] = gpu_series
    
    return telemetry


def inject_fracture(telemetry: Dict[str, List[List[float]]], 
                   fracture_type: str, 
                   start_time_hours: float) -> Dict[str, List[List[float]]]:
    """
    Inject fracture pattern into telemetry with realistic degradation.
    
    Args:
        telemetry: Baseline telemetry dictionary
        fracture_type: 'substrate_overload' or 'infrastructure_saturation'
        start_time_hours: When to start fracture (hours from beginning)
    
    Returns:
        Modified telemetry with fracture injected
    """
    # Determine sampling rate from data
    if not telemetry or not telemetry.get('gpu_temps'):
        return telemetry
    
    num_samples = len(telemetry['gpu_temps'][0])
    duration_hours = num_samples / 3600  # Assuming 1Hz
    start_sample = int(start_time_hours * 3600)
    
    if fracture_type == 'substrate_overload':
        # Thermal/power/cooling degradation
        affected_metrics = ['gpu_temps', 'power_draw', 'cooling_flow']
        degradation_rate = 0.15  # 15% degradation over fracture period
        
    elif fracture_type == 'infrastructure_saturation':
        # NVLink/NCCL degradation
        affected_metrics = ['nvlink_bw', 'collective_latency', 'memory_usage']
        degradation_rate = 0.20  # 20% degradation over fracture period
        
    else:
        return telemetry
    
    # Apply degradation
    for metric_name in affected_metrics:
        if metric_name not in telemetry:
            continue
        
        min_val, max_val = METRIC_RANGES.get(metric_name, (0.0, 1.0))
        
        for gpu_id in range(len(telemetry[metric_name])):
            series = telemetry[metric_name][gpu_id]
            
            for sample_idx in range(start_sample, len(series)):
                # Calculate degradation factor (0.0 at start, 1.0 at end)
                progress = (sample_idx - start_sample) / (len(series) - start_sample)
                degradation = degradation_rate * progress
                
                current_value = series[sample_idx]
                
                # Apply degradation
                if metric_name in ['gpu_temps', 'power_draw', 'collective_latency', 'memory_usage']:
                    # Increase (worse)
                    degraded_value = current_value + (max_val - current_value) * degradation
                else:
                    # Decrease (worse)
                    degraded_value = current_value - (current_value - min_val) * degradation
                
                series[sample_idx] = max(min_val, min(max_val, degraded_value))
    
    return telemetry


def add_realistic_noise(telemetry: Dict[str, List[List[float]]], 
                       noise_level: float = 0.02) -> Dict[str, List[List[float]]]:
    """
    Add Gaussian noise to make telemetry realistic.
    
    Args:
        telemetry: Telemetry dictionary
        noise_level: Standard deviation as fraction of range
    
    Returns:
        Telemetry with noise added
    """
    for metric_name, gpu_series in telemetry.items():
        min_val, max_val = METRIC_RANGES.get(metric_name, (0.0, 1.0))
        noise_std = (max_val - min_val) * noise_level
        
        for gpu_id in range(len(gpu_series)):
            series = gpu_series[gpu_id]
            
            for sample_idx in range(len(series)):
                noise = random.gauss(0, noise_std)
                series[sample_idx] = max(min_val, min(max_val, series[sample_idx] + noise))
    
    return telemetry


def export_to_dict(telemetry: Dict[str, List[List[float]]], 
                  time_index: int = -1) -> Dict[str, List[Dict]]:
    """
    Export telemetry at specific time index to dictionary format.
    
    Args:
        telemetry: Full telemetry dictionary
        time_index: Time index to export (-1 for latest)
    
    Returns:
        Dictionary with 'gpus' key containing list of GPU telemetry dicts
    """
    if not telemetry:
        return {'gpus': []}
    
    num_gpus = len(next(iter(telemetry.values())))
    
    gpu_list = []
    for gpu_id in range(num_gpus):
        gpu_dict = {}
        
        for metric_name, gpu_series in telemetry.items():
            if gpu_id < len(gpu_series) and time_index < len(gpu_series[gpu_id]):
                gpu_dict[metric_name] = gpu_series[gpu_id][time_index]
        
        gpu_list.append(gpu_dict)
    
    return {'gpus': gpu_list}


# Example usage
if __name__ == '__main__':
    print("Generating 24h synthetic telemetry for 72 GPUs...")
    
    # Generate baseline (healthy)
    telemetry = generate_baseline_telemetry(num_gpus=72, duration_hours=24, sampling_rate_hz=1)
    
    print(f"Generated {len(telemetry)} metrics")
    print(f"Each metric has {len(telemetry['gpu_temps'])} GPU time series")
    print(f"Each time series has {len(telemetry['gpu_temps'][0])} samples")
    
    # Inject substrate overload at T-18h
    print("\nInjecting substrate overload fracture at T-18h...")
    telemetry = inject_fracture(telemetry, 'substrate_overload', start_time_hours=6.0)
    
    # Add realistic noise
    telemetry = add_realistic_noise(telemetry, noise_level=0.02)
    
    # Export snapshot at T-0 (latest)
    snapshot = export_to_dict(telemetry, time_index=-1)
    
    print(f"\nSnapshot at T-0:")
    print(f"Number of GPUs: {len(snapshot['gpus'])}")
    print(f"Sample GPU metrics: {list(snapshot['gpus'][0].keys())}")
    print(f"GPU 0 temperature: {snapshot['gpus'][0]['gpu_temps']:.1f}°C")
    print(f"GPU 0 NVLink BW: {snapshot['gpus'][0]['nvlink_bw']:.2f} TB/s")
