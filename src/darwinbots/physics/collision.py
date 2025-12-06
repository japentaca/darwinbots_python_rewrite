"""
Collision detection and response for Darwinbots.
Handles circle-circle collisions between bots and other entities.
"""

import math
from typing import Tuple, Optional


def distance(x1: float, y1: float, x2: float, y2: float) -> float:
    """
    Calculate Euclidean distance between two points.
    
    Args:
        x1, y1: First point coordinates
        x2, y2: Second point coordinates
        
    Returns:
        Distance between the points
    """
    dx = x2 - x1
    dy = y2 - y1
    return math.sqrt(dx * dx + dy * dy)


def circle_collision(x1: float, y1: float, r1: float,
                     x2: float, y2: float, r2: float) -> bool:
    """
    Check if two circles are colliding.
    
    Args:
        x1, y1: Center of first circle
        r1: Radius of first circle
        x2, y2: Center of second circle
        r2: Radius of second circle
        
    Returns:
        True if circles are colliding, False otherwise
    """
    dist = distance(x1, y1, x2, y2)
    return dist < (r1 + r2)


def resolve_collision(x1: float, y1: float, vx1: float, vy1: float, m1: float, r1: float,
                     x2: float, y2: float, vx2: float, vy2: float, m2: float, r2: float,
                     elasticity: float = 0.8) -> Tuple[float, float, float, float, float, float, float, float]:
    """
    Resolve collision between two circles using elastic collision physics.
    
    Args:
        x1, y1: Center of first circle
        vx1, vy1: Velocity of first circle
        m1: Mass of first circle
        r1: Radius of first circle
        x2, y2: Center of second circle
        vx2, vy2: Velocity of second circle
        m2: Mass of second circle
        r2: Radius of second circle
        elasticity: Coefficient of restitution (0 = perfectly inelastic, 1 = perfectly elastic)
        
    Returns:
        Tuple of (new_x1, new_y1, new_vx1, new_vy1, new_x2, new_y2, new_vx2, new_vy2)
    """
    # Calculate distance between centers
    dx = x2 - x1
    dy = y2 - y1
    dist = math.sqrt(dx * dx + dy * dy)
    
    # Avoid division by zero
    if dist == 0:
        dist = 0.01
        dx = 0.01
        dy = 0
    
    # Normalize collision vector
    nx = dx / dist
    ny = dy / dist
    
    # Separate circles if overlapping
    overlap = (r1 + r2) - dist
    if overlap > 0:
        # Move circles apart proportional to their masses
        total_mass = m1 + m2
        move1 = overlap * (m2 / total_mass)
        move2 = overlap * (m1 / total_mass)
        
        x1 -= nx * move1
        y1 -= ny * move1
        x2 += nx * move2
        y2 += ny * move2
    
    # Calculate relative velocity
    dvx = vx1 - vx2
    dvy = vy1 - vy2
    
    # Calculate relative velocity in collision normal direction
    dvn = dvx * nx + dvy * ny
    
    # Don't resolve if velocities are separating
    if dvn >= 0:
        return x1, y1, vx1, vy1, x2, y2, vx2, vy2
    
    # Calculate impulse scalar
    impulse = -(1 + elasticity) * dvn / (1/m1 + 1/m2)
    
    # Apply impulse
    vx1 += impulse * nx / m1
    vy1 += impulse * ny / m1
    vx2 -= impulse * nx / m2
    vy2 -= impulse * ny / m2
    
    return x1, y1, vx1, vy1, x2, y2, vx2, vy2


def raycast(x1: float, y1: float, angle: float, max_dist: float,
           obstacles: list) -> Optional[Tuple[float, float, float, object]]:
    """
    Cast a ray from a point in a direction to find the nearest obstacle.
    Used for vision systems.
    
    Args:
        x1, y1: Starting point
        angle: Ray direction in radians
        max_dist: Maximum distance to check
        obstacles: List of (x, y, radius, obj) tuples representing obstacles
        
    Returns:
        Tuple of (hit_x, hit_y, distance, obj) if hit, None if no hit
    """
    # Ray direction
    dx = math.cos(angle)
    dy = math.sin(angle)
    
    closest_hit = None
    closest_dist = max_dist
    
    for ox, oy, radius, obj in obstacles:
        # Vector from ray start to circle center
        fx = ox - x1
        fy = oy - y1
        
        # Project onto ray direction
        projection = fx * dx + fy * dy
        
        # Skip if behind ray
        if projection < 0:
            continue
            
        # Find closest point on ray to circle center
        closest_x = x1 + dx * projection
        closest_y = y1 + dy * projection
        
        # Distance from circle center to closest point
        dist_to_ray = distance(ox, oy, closest_x, closest_y)
        
        # Check if ray intersects circle
        if dist_to_ray <= radius:
            # Calculate actual hit distance
            hit_offset = math.sqrt(radius * radius - dist_to_ray * dist_to_ray)
            hit_dist = projection - hit_offset
            
            if 0 <= hit_dist < closest_dist:
                closest_dist = hit_dist
                hit_x = x1 + dx * hit_dist
                hit_y = y1 + dy * hit_dist
                closest_hit = (hit_x, hit_y, hit_dist, obj)
    
    return closest_hit
