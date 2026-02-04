"""
Fracture Detector — Early Warning System

Identifies Infrastructure Saturation and Substrate Overload 6-18h before failure
using glyph state patterns. Uses rule-based logic, no ML inference.

Fracture Families:
- Family I: Substrate Overload (thermal/power/cooling)
- Family II: Infrastructure Saturation (nvlink/nccl/sharp)
"""

from typing import List, Dict, Optional
import statistics


# Fracture thresholds
PHASE_STABLE = 0.95
PHASE_TENSION = 0.90
PHASE_STRESS = 0.85
PHASE_FAILURE = 0.80

# Fracture family definitions
FRACTURE_FAMILIES = {
    'family_I_substrate_overload': {
        'name': 'Substrate Overload',
        'condition': lambda g: g.get('G3_rack_organism', 1.0) < 0.90 and g.get('G2_nvlink_fabric', 1.0) < 0.92,
        'lead_time_hours': 12,
        'components': ['thermal', 'power', 'cooling'],
        'description': 'Thermal/power ecosystem reaching capacity limits'
    },
    'family_II_infrastructure_saturation': {
        'name': 'Infrastructure Saturation',
        'condition': lambda g: g.get('G2_nvlink_fabric', 1.0) < 0.88 and g.get('G7_nccl_sync', 1.0) < 0.85,
        'lead_time_hours': 8,
        'components': ['nvlink', 'nccl', 'sharp'],
        'description': 'Communication fabric saturating under collective load'
    }
}


def assess_severity(glyph_states: Dict[str, float]) -> str:
    """
    Assess fracture severity from glyph states.
    
    Args:
        glyph_states: Dictionary of glyph health scores
    
    Returns:
        Severity level: 'low', 'medium', 'high', 'critical'
    """
    # Get minimum glyph health
    min_health = min(glyph_states.values()) if glyph_states else 1.0
    
    if min_health >= PHASE_TENSION:
        return 'low'
    elif min_health >= PHASE_STRESS:
        return 'medium'
    elif min_health >= PHASE_FAILURE:
        return 'high'
    else:
        return 'critical'


def calculate_lead_time(glyph_trajectory: List[float], failure_threshold: float = PHASE_FAILURE) -> float:
    """
    Estimate hours until failure based on glyph trajectory.
    
    Args:
        glyph_trajectory: List of glyph health scores over time (most recent last)
        failure_threshold: Health score threshold for failure
    
    Returns:
        Estimated hours until failure (0.0 if already failed or trajectory unclear)
    """
    if len(glyph_trajectory) < 2:
        return 0.0
    
    current_health = glyph_trajectory[-1]
    
    if current_health <= failure_threshold:
        return 0.0  # Already failed
    
    # Calculate rate of decline (health units per hour)
    # Assume each sample is 1 hour apart
    recent_samples = glyph_trajectory[-5:] if len(glyph_trajectory) >= 5 else glyph_trajectory
    
    if len(recent_samples) < 2:
        return 0.0
    
    # Linear regression slope
    n = len(recent_samples)
    x = list(range(n))
    y = recent_samples
    
    x_mean = statistics.mean(x)
    y_mean = statistics.mean(y)
    
    numerator = sum((x[i] - x_mean) * (y[i] - y_mean) for i in range(n))
    denominator = sum((x[i] - x_mean) ** 2 for i in range(n))
    
    if denominator == 0:
        return 0.0
    
    slope = numerator / denominator  # Health change per hour
    
    if slope >= 0:
        return 0.0  # Health improving or stable
    
    # Calculate hours until failure threshold
    health_to_failure = current_health - failure_threshold
    hours_to_failure = health_to_failure / abs(slope)
    
    return max(0.0, hours_to_failure)


def identify_affected_components(fracture_family: str) -> List[str]:
    """
    List components affected by fracture family.
    
    Args:
        fracture_family: Fracture family ID
    
    Returns:
        List of affected component names
    """
    family_def = FRACTURE_FAMILIES.get(fracture_family, {})
    return family_def.get('components', [])


def detect_fractures(glyph_history: List[Dict[str, float]]) -> List[Dict]:
    """
    Detect active fracture families from glyph history.
    
    Args:
        glyph_history: List of glyph state dictionaries over time (most recent last)
    
    Returns:
        List of fracture event dictionaries with family, severity, lead_time, etc.
    
    Example:
        >>> history = [
        ...     {'G2_nvlink_fabric': 0.95, 'G3_rack_organism': 0.92, ...},
        ...     {'G2_nvlink_fabric': 0.90, 'G3_rack_organism': 0.88, ...},
        ...     {'G2_nvlink_fabric': 0.87, 'G3_rack_organism': 0.85, ...}
        ... ]
        >>> fractures = detect_fractures(history)
        >>> print(fractures[0]['family'])  # 'Substrate Overload'
    """
    if not glyph_history:
        return []
    
    current_glyphs = glyph_history[-1]
    fracture_events = []
    
    # Check each fracture family
    for family_id, family_def in FRACTURE_FAMILIES.items():
        condition_func = family_def['condition']
        
        # Check if condition is met
        if condition_func(current_glyphs):
            # Fracture detected
            severity = assess_severity(current_glyphs)
            
            # Calculate lead time for key glyphs
            key_glyphs = []
            if 'substrate' in family_id:
                key_glyphs = ['G3_rack_organism', 'G2_nvlink_fabric']
            elif 'infrastructure' in family_id:
                key_glyphs = ['G2_nvlink_fabric', 'G7_nccl_sync']
            
            lead_times = []
            for glyph_id in key_glyphs:
                trajectory = [g.get(glyph_id, 1.0) for g in glyph_history]
                lead_time = calculate_lead_time(trajectory)
                if lead_time > 0:
                    lead_times.append(lead_time)
            
            estimated_lead_time = min(lead_times) if lead_times else family_def['lead_time_hours']
            
            fracture_event = {
                'family': family_def['name'],
                'family_id': family_id,
                'severity': severity,
                'lead_time_hours': estimated_lead_time,
                'components': family_def['components'],
                'description': family_def['description'],
                'detected_at': len(glyph_history) - 1,  # Index in history
                'glyph_states': {k: v for k, v in current_glyphs.items() if k in key_glyphs}
            }
            
            fracture_events.append(fracture_event)
    
    return fracture_events


def get_fracture_phase(health_score: float) -> str:
    """
    Get fracture phase from health score.
    
    Args:
        health_score: Glyph health score [0.0, 1.0]
    
    Returns:
        Phase name: 'stable', 'tension', 'stress', 'failure'
    """
    if health_score >= PHASE_STABLE:
        return 'stable'
    elif health_score >= PHASE_TENSION:
        return 'tension'
    elif health_score >= PHASE_STRESS:
        return 'stress'
    else:
        return 'failure'


# Example usage
if __name__ == '__main__':
    # Example glyph history showing degradation
    example_history = [
        # T-18h: Healthy
        {
            'G2_nvlink_fabric': 0.95,
            'G3_rack_organism': 0.94,
            'G7_nccl_sync': 0.93,
            'G5_attestation': 0.98,
            'G6_goodput': 0.92
        },
        # T-12h: Tension
        {
            'G2_nvlink_fabric': 0.91,
            'G3_rack_organism': 0.89,
            'G7_nccl_sync': 0.90,
            'G5_attestation': 0.97,
            'G6_goodput': 0.90
        },
        # T-6h: Stress
        {
            'G2_nvlink_fabric': 0.87,
            'G3_rack_organism': 0.85,
            'G7_nccl_sync': 0.86,
            'G5_attestation': 0.96,
            'G6_goodput': 0.88
        },
        # T-0: Critical
        {
            'G2_nvlink_fabric': 0.83,
            'G3_rack_organism': 0.81,
            'G7_nccl_sync': 0.82,
            'G5_attestation': 0.95,
            'G6_goodput': 0.85
        }
    ]
    
    # Detect fractures
    fractures = detect_fractures(example_history)
    
    print("Fracture Detection Results:")
    print("=" * 80)
    for fracture in fractures:
        print(f"Family: {fracture['family']}")
        print(f"Severity: {fracture['severity']}")
        print(f"Lead Time: {fracture['lead_time_hours']:.1f} hours")
        print(f"Components: {', '.join(fracture['components'])}")
        print(f"Description: {fracture['description']}")
        print(f"Glyph States: {fracture['glyph_states']}")
        print("-" * 80)
    
    if not fractures:
        print("No fractures detected - system healthy")
    print("=" * 80)
