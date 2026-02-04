"""
Economics Calculator — ROI and Incident Savings

Calculates economic impact of fracture prevention: incident savings, payback period, ROI.

Economic Model:
- GPU hour cost: $2.50
- Rack downtime cost: $180,000/hour
- Incident duration: 3-9 hours
- Prevention value multiplier: 10x
- Deployment cost: $50,000
"""

from typing import Dict, List


# Economic parameters
GPU_HOUR_COST_USD = 2.5
RACK_DOWNTIME_COST_USD_PER_HOUR = 180000
INCIDENT_DURATION_HOURS_MIN = 3
INCIDENT_DURATION_HOURS_MAX = 9
PREVENTION_VALUE_MULTIPLIER = 10
DEPLOYMENT_COST_USD = 50000


def calculate_incident_cost(severity: str, duration_hours: float, num_gpus: int = 72) -> float:
    """
    Calculate cost of single incident.
    
    Args:
        severity: 'low', 'medium', 'high', 'critical'
        duration_hours: Incident duration in hours
        num_gpus: Number of GPUs affected
    
    Returns:
        Total incident cost in USD
    
    Example:
        >>> cost = calculate_incident_cost('high', 6.0, 72)
        >>> print(f"${cost:,.0f}")  # $1,080,000
    """
    # Base cost: rack downtime
    rack_cost = RACK_DOWNTIME_COST_USD_PER_HOUR * duration_hours
    
    # GPU compute cost
    gpu_cost = GPU_HOUR_COST_USD * num_gpus * duration_hours
    
    # Severity multiplier
    severity_multipliers = {
        'low': 0.5,
        'medium': 1.0,
        'high': 1.5,
        'critical': 2.0
    }
    multiplier = severity_multipliers.get(severity, 1.0)
    
    total_cost = (rack_cost + gpu_cost) * multiplier
    
    return total_cost


def calculate_prevention_savings(fractures_prevented_per_year: int, 
                                 avg_incident_cost: float) -> float:
    """
    Calculate annual savings from fracture prevention.
    
    Args:
        fractures_prevented_per_year: Number of incidents prevented annually
        avg_incident_cost: Average cost per incident
    
    Returns:
        Annual savings in USD
    """
    return fractures_prevented_per_year * avg_incident_cost * PREVENTION_VALUE_MULTIPLIER


def calculate_payback_period(deployment_cost: float, annual_savings: float) -> float:
    """
    Calculate payback period in days.
    
    Args:
        deployment_cost: One-time deployment cost
        annual_savings: Annual savings from prevention
    
    Returns:
        Payback period in days
    """
    if annual_savings <= 0:
        return float('inf')
    
    payback_years = deployment_cost / annual_savings
    payback_days = payback_years * 365
    
    return payback_days


def generate_roi_report(fracture_history: List[Dict]) -> Dict:
    """
    Generate comprehensive ROI report.
    
    Args:
        fracture_history: List of detected fracture events
    
    Returns:
        Dictionary with ROI metrics
    
    Example:
        >>> fractures = [
        ...     {'severity': 'high', 'lead_time_hours': 12},
        ...     {'severity': 'critical', 'lead_time_hours': 8}
        ... ]
        >>> report = generate_roi_report(fractures)
        >>> print(f"Total savings: ${report['total_savings_usd']:,.0f}")
    """
    if not fracture_history:
        return {
            'total_incidents_prevented': 0,
            'total_savings_usd': 0.0,
            'payback_period_days': float('inf'),
            'roi_percent': 0.0,
            'annual_savings_usd': 0.0
        }
    
    # Calculate costs for each fracture
    incident_costs = []
    
    for fracture in fracture_history:
        severity = fracture.get('severity', 'medium')
        
        # Estimate duration based on severity
        if severity == 'critical':
            duration = INCIDENT_DURATION_HOURS_MAX
        elif severity == 'high':
            duration = (INCIDENT_DURATION_HOURS_MIN + INCIDENT_DURATION_HOURS_MAX) / 2
        elif severity == 'medium':
            duration = INCIDENT_DURATION_HOURS_MIN + 1
        else:
            duration = INCIDENT_DURATION_HOURS_MIN
        
        cost = calculate_incident_cost(severity, duration, num_gpus=72)
        incident_costs.append(cost)
    
    # Calculate totals
    total_incidents = len(fracture_history)
    avg_incident_cost = sum(incident_costs) / len(incident_costs) if incident_costs else 0
    
    # Assume fractures detected represent 1 month of operation
    # Extrapolate to annual
    months_observed = 1
    incidents_per_year = (total_incidents / months_observed) * 12
    
    annual_savings = calculate_prevention_savings(int(incidents_per_year), avg_incident_cost)
    payback_days = calculate_payback_period(DEPLOYMENT_COST_USD, annual_savings)
    
    # Calculate ROI
    if DEPLOYMENT_COST_USD > 0:
        roi_percent = ((annual_savings - DEPLOYMENT_COST_USD) / DEPLOYMENT_COST_USD) * 100
    else:
        roi_percent = 0.0
    
    return {
        'total_incidents_prevented': total_incidents,
        'total_savings_usd': sum(incident_costs) * PREVENTION_VALUE_MULTIPLIER,
        'payback_period_days': payback_days,
        'roi_percent': roi_percent,
        'annual_savings_usd': annual_savings,
        'avg_incident_cost_usd': avg_incident_cost,
        'deployment_cost_usd': DEPLOYMENT_COST_USD,
        'incidents_per_year_projected': incidents_per_year
    }


def format_currency(amount: float) -> str:
    """Format amount as USD currency string."""
    if amount >= 1_000_000:
        return f"${amount/1_000_000:.1f}M"
    elif amount >= 1_000:
        return f"${amount/1_000:.0f}K"
    else:
        return f"${amount:.0f}"


def print_roi_report(report: Dict):
    """
    Print formatted ROI report.
    
    Args:
        report: ROI report dictionary from generate_roi_report()
    """
    print("=" * 80)
    print("MANDJETU 2.0 — ECONOMIC IMPACT REPORT")
    print("=" * 80)
    print()
    print(f"Incidents Prevented:        {report['total_incidents_prevented']}")
    print(f"Projected Annual Incidents: {report['incidents_per_year_projected']:.1f}")
    print()
    print(f"Average Incident Cost:      {format_currency(report['avg_incident_cost_usd'])}")
    print(f"Total Savings (Observed):   {format_currency(report['total_savings_usd'])}")
    print(f"Annual Savings (Projected): {format_currency(report['annual_savings_usd'])}")
    print()
    print(f"Deployment Cost:            {format_currency(report['deployment_cost_usd'])}")
    print(f"Payback Period:             {report['payback_period_days']:.1f} days")
    print(f"ROI (First Year):           {report['roi_percent']:.0f}%")
    print()
    print("=" * 80)
    print("Economic Model:")
    print(f"  - GPU hour cost: ${GPU_HOUR_COST_USD}")
    print(f"  - Rack downtime cost: ${RACK_DOWNTIME_COST_USD_PER_HOUR:,}/hour")
    print(f"  - Prevention value multiplier: {PREVENTION_VALUE_MULTIPLIER}x")
    print("=" * 80)


# Example usage
if __name__ == '__main__':
    # Example fracture history
    example_fractures = [
        {'severity': 'high', 'lead_time_hours': 12, 'family': 'Substrate Overload'},
        {'severity': 'critical', 'lead_time_hours': 8, 'family': 'Infrastructure Saturation'},
        {'severity': 'medium', 'lead_time_hours': 15, 'family': 'Substrate Overload'}
    ]
    
    # Generate ROI report
    report = generate_roi_report(example_fractures)
    
    # Print formatted report
    print_roi_report(report)
    
    print("\nKey Insights:")
    print(f"  - Preventing {report['total_incidents_prevented']} incidents saved {format_currency(report['total_savings_usd'])}")
    print(f"  - System pays for itself in {report['payback_period_days']:.0f} days")
    print(f"  - First-year ROI: {report['roi_percent']:.0f}%")
