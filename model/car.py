"""La voiture : commandes du joueur et physique."""

import math
from constants import (
    CAR_WHEELBASE, BOOST_ACCELERATION,
    CAR_ENGINE_ACCELERATION, CAR_BRAKE_DECELERATION,
    CAR_REVERSE_ACCELERATION, CAR_MAX_REVERSE_SPEED,
    CAR_MAX_STEERING_ANGLE, CAR_STEERING_SPEED, CAR_STEERING_RETURN_SPEED,
    AIR_DRAG, ROLLING_RESISTANCE,
)


class Car:
    """Une voiture pilotée par un joueur.

    La vitesse (vx, vy) et l'orientation (angle) sont séparées :
    quand elles ne pointent pas dans la même direction, la voiture dérape.
    L'angle est en degrés : 0 = droite, 90 = haut.
    """

    def __init__(self, x: float, y: float, angle: float = 0.0):
        """Crée la voiture à l'arrêt en (x, y)."""
        self.reset(x, y, angle)

    def reset(self, x: float, y: float, angle: float) -> None:
        """Remet la voiture à l'arrêt en (x, y)."""
        self.x = x
        self.y = y
        self.vx: float = 0.0
        self.vy: float = 0.0
        self.angle: float = angle
        self.steering_angle: float = 0.0
        self.is_drifting: bool = False
        self.boost_time: float = 0.0
        self.clear_inputs()

    def clear_inputs(self) -> None:
        """Efface les commandes de la frame."""
        self.throttle: int = 0
        self.steer_input: int = 0

    def start_boost(self, duration: float) -> None:
        """Active le boost pendant `duration` secondes."""
        self.boost_time = max(self.boost_time, duration)

    # Les commandes ne font que noter ce que veut le joueur.
    # Le calcul est fait dans update().

    def accelerate(self) -> None:
        """Le joueur veut accélérer."""
        self.throttle = 1

    def brake(self) -> None:
        """Le joueur veut freiner (ou reculer s'il est arrêté)."""
        self.throttle = -1

    def steer_left(self) -> None:
        """Le joueur veut tourner à gauche."""
        self.steer_input = 1

    def steer_right(self) -> None:
        """Le joueur veut tourner à droite."""
        self.steer_input = -1

    def forward_vector(self) -> tuple[float, float]:
        """Direction vers l'avant de la voiture."""
        rad = math.radians(self.angle)
        return math.cos(rad), -math.sin(rad)

    def left_vector(self) -> tuple[float, float]:
        """Direction vers la gauche de la voiture."""
        rad = math.radians(self.angle)
        return -math.sin(rad), -math.cos(rad)

    def speed(self) -> float:
        """Vitesse vers l'avant (négative en marche arrière)."""
        fx, fy = self.forward_vector()
        return self.vx * fx + self.vy * fy

    def update(self, dt: float, terrain) -> None:
        """Fait avancer la voiture de dt secondes sur ce terrain."""
        self._update_steering(dt)

        # 1. On sépare la vitesse en "vers l'avant" et "sur le côté".
        fx, fy = self.forward_vector()
        lx, ly = self.left_vector()
        v_long = self.vx * fx + self.vy * fy
        v_lat = self.vx * lx + self.vy * ly

        # 2. Moteur, freins et boost.
        v_long = self._apply_throttle(v_long, dt, terrain.traction)
        if self.boost_time > 0:
            v_long += BOOST_ACCELERATION * dt
            self.boost_time = max(0.0, self.boost_time - dt)

        # 3. La voiture tourne. En marche arrière, v_long < 0,
        #    donc elle tourne dans l'autre sens (comme une vraie voiture).
        yaw_rate = v_long * math.tan(math.radians(self.steering_angle)) / CAR_WHEELBASE
        self.angle = (self.angle + math.degrees(yaw_rate * dt)) % 360

        # 4. La voiture a tourné mais pas sa vitesse :
        #    une partie de la vitesse passe sur le côté.
        world_vx = v_long * fx + v_lat * lx
        world_vy = v_long * fy + v_lat * ly
        fx, fy = self.forward_vector()
        lx, ly = self.left_vector()
        v_long = world_vx * fx + world_vy * fy
        v_lat = world_vx * lx + world_vy * ly

        # 5. Les pneus adhèrent ou la voiture dérape.
        v_lat = self._apply_lateral_grip(v_lat, dt, terrain.grip,
                                         terrain.drift_friction)

        # 6. Frottement de l'air, puis déplacement.
        self.vx = v_long * fx + v_lat * lx
        self.vy = v_long * fy + v_lat * ly
        air = max(0.0, 1.0 - AIR_DRAG * dt)
        self.vx *= air
        self.vy *= air
        self.x += self.vx * dt
        self.y += self.vy * dt

        self.clear_inputs()

    def _update_steering(self, dt: float) -> None:
        """Tourne le volant, ou le remet droit si on lâche."""
        if self.steer_input != 0:
            self.steering_angle += self.steer_input * CAR_STEERING_SPEED * dt
            self.steering_angle = max(-CAR_MAX_STEERING_ANGLE,
                                      min(CAR_MAX_STEERING_ANGLE, self.steering_angle))
        else:
            step = CAR_STEERING_RETURN_SPEED * dt
            if abs(self.steering_angle) <= step:
                self.steering_angle = 0.0
            else:
                self.steering_angle -= math.copysign(step, self.steering_angle)

    def _apply_throttle(self, v_long: float, dt: float, traction: float) -> float:
        """Calcule la nouvelle vitesse vers l'avant (moteur, frein, marche arrière)."""
        if self.throttle > 0:
            if v_long < 0:  # on recule : avancer sert d'abord à freiner
                return min(0.0, v_long + CAR_BRAKE_DECELERATION * traction * dt)
            return v_long + CAR_ENGINE_ACCELERATION * traction * dt

        if self.throttle < 0:
            if v_long > 0:  # on avance : on freine
                return max(0.0, v_long - CAR_BRAKE_DECELERATION * traction * dt)
            return max(-CAR_MAX_REVERSE_SPEED,
                       v_long - CAR_REVERSE_ACCELERATION * traction * dt)

        # Aucune touche : la voiture ralentit toute seule.
        step = ROLLING_RESISTANCE * dt
        if abs(v_long) <= step:
            return 0.0
        return v_long - math.copysign(step, v_long)

    def _apply_lateral_grip(self, v_lat: float, dt: float, grip: float,
                            drift_friction: float) -> float:
        """Décide si la voiture adhère ou dérape, et calcule la vitesse sur le côté.

        Si les pneus peuvent annuler la vitesse sur le côté, la voiture adhère.
        Sinon, elle dérape et ne ralentit que grâce à drift_friction.
        """
        if abs(v_lat) <= grip * dt:
            self.is_drifting = False
            return 0.0

        self.is_drifting = True
        step = drift_friction * dt
        if abs(v_lat) <= step:
            return 0.0
        return v_lat - math.copysign(step, v_lat)
