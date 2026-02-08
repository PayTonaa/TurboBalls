"""
Physics Engine for ball collision simulation.

This module implements a continuous collision detection (CCD) physics engine
that handles ball movement, wall collisions, and ball-to-ball collisions
using elastic collision physics. All calculations use Decimal for precision.
"""

from decimal import Decimal


class PhysicEngine:
    """
    Physics engine for simulating ball collisions and movement.

    Implements continuous collision detection (CCD) to prevent tunneling
    Implements adaptive substepping for stability and precision.
    and ensures deterministic simulation results.
    Uses elastic collision
    physics with momentum and energy conservation.

    Attributes:
        balls (list[Ball]): List of Ball objects to simulate.
        ppm_dec (Decimal): Pixels per meter as Decimal for calculations.
        width (Decimal): Board width in meters (half-width from center).
        height (Decimal): Board height in meters (half-height from center).
        eps (Decimal): Epsilon value for floating-point comparisons.
        max_iterations (int): Max iterations per time step to prevent loops.
        LARGE_TIME (Decimal): Large time value representing "no collision".

    Example:
        # Board boundaries: 8 meters per side (total 16meters (-x;x))
        #[800/50 = 16]
        >>> engine = PhysicEngine(balls, ppm=50)
        # Move 1ms forward
        >>> engine.move_balls(Decimal('0.001'))
    """

    LARGE_TIME = Decimal('1000000')
    # === Numerical stability limits ===
    MAX_DV = Decimal("1.0")
    MAX_SUBSTEP = Decimal("0.05")

    def __init__(self, balls, ppm):
        """
        Initialize physics engine with balls and board configuration.

        Args:
            balls (list[Ball]): List of Ball objects to simulate.
            ppm (int): Pixels per meter conversion factor.

        """
        self.balls = balls
        ppm_dec = Decimal(str(ppm))
        self.ppm_dec = ppm_dec
        self.width = Decimal('800') / (Decimal('2') * ppm_dec)
        self.height = Decimal('800') / (Decimal('2') * ppm_dec)

        # prevents infinite loops from tiny moves
        self.eps = Decimal('0.000001')
        self.max_iterations = 50

    def update_ppm(self, new_ppm):
        """
        Update PPM and recalculate board boundaries.

        When PPM changes, the physical boundaries (in meters) change,
        so we need to recalculate width and height.

        Args:
            new_ppm (int): New pixels per meter value.
        """

        new_ppm = int(new_ppm)
        self.ppm_dec = Decimal(str(new_ppm))
        self.width = Decimal('800') / (Decimal('2') * self.ppm_dec)
        self.height = Decimal('800') / (Decimal('2') * self.ppm_dec)

    def _move_balls_internal(self, delta):
        """
        Move all balls forward in time using continuous collision detection.

        Uses CCD to find and resolve collisions in chronological order.
        Each iteration finds the earliest collision, moves balls to that point,
        resolves the collision, and continues with remaining time.

        Args:
            delta (Decimal): Time step in seconds to simulate.

        Algorithm:
                    1. Find earliest collision in remaining time
                    2. Move all balls along quadratic path (using 1/2*a*t^2)
                    3. Update velocities
                    4. Resolve collision
                    5. Repeat until no time remaining or max iterations reached

        """
        remaining_time = delta
        iteration = 0
        HALF = Decimal("0.5")

        while (remaining_time > self.eps and
               iteration < self.max_iterations):
            iteration += 1

            t_tocol, col_type, col_data = self.find_earliest_collision(
                remaining_time)

            for ball in self.balls:
                ax, ay = ball.acceleration
                vx, vy = ball.speed

                factor = HALF * (t_tocol ** 2)

                ball.position = (
                    ball.position[0] + vx * t_tocol + ax * factor,
                    ball.position[1] + vy * t_tocol + ay * factor
                )

                ball.speed = (
                    vx + ax * t_tocol,
                    vy + ay * t_tocol
                )

            if col_type == 'wall':
                self.resolve_wall_bounce(col_data)
            elif col_type == 'ball':
                self.ball_crash(col_data[0], col_data[1])
            else:
                break

            remaining_time -= t_tocol
            # ===== !SAFETY! ====#
            # practically unused
            for ball in self.balls:
                self.constrain_to_bounds(ball)

    def move_balls(self, delta):
        """
        Advance the simulation by the given time step
        using adaptive substepping.

        This is the public interface for the physics engine. It ensures
        numerical stability by subdividing the requested time step into
        smaller substeps if the input delta is too large or if high
        acceleration could cause instability (large velocity jumps).

        Args:
            delta (Decimal|float|str): Total time step in seconds to
                simulate.

        Algorithm:
            1. Validate input and convert delta to Decimal
            2. Calculate maximum velocity change potential based on
               acceleration
            3. Determine number of substeps based on MAX_DV and
               MAX_SUBSTEP
            4. Divide delta into equal, stable sub-intervals (sub_dt)
            5. Execute internal CCD movement loop for each substep
        """
        delta = Decimal(str(delta))
        if delta <= Decimal("0"):
            return
        # === determine required substepping ===
        max_dv = Decimal("0")
        for ball in self.balls:
            ax, ay = ball.acceleration
            dv = max(abs(ax * delta), abs(ay * delta))
            if dv > max_dv:
                max_dv = dv

        # substeps required
        steps_acc = int(max_dv / self.MAX_DV)
        steps_dt = int(delta / self.MAX_SUBSTEP)

        steps = max(steps_acc, steps_dt, 1)
        sub_dt = delta / steps

        for _ in range(steps):
            self._move_balls_internal(sub_dt)

    def find_earliest_collision(self, current_remaining_time):
        """
        Find the earliest collision in the remaining time.

        Checks all balls for wall collisions and all ball pairs for
        ball-to-ball collisions. Returns the earliest one.

        Args:
            current_remaining_time (Decimal): Maximum time to search.

        Returns:
            tuple: (time, collision_type, collision_data)
                - time (Decimal): Time until collision (or remaining_time)
                - collision_type (str|None): 'wall', 'ball', or None
                - collision_data: Ball object (wall) or (ball1, ball2) tuple
        """
        earliest_t = current_remaining_time
        collision_type = None
        collision_data = None

        for ball in self.balls:
            r = ball.diameter / Decimal('2')
            t, hit = self.prediction(ball.position[0], ball.position[1],
                                     ball.speed[0], ball.speed[1], r)
            if hit and t < earliest_t:
                earliest_t = t
                collision_type = 'wall'
                collision_data = ball

        for i in range(len(self.balls)):
            b1 = self.balls[i]
            for j in range(i + 1, len(self.balls)):
                b2 = self.balls[j]

                # dp = position difference, dv = velocity difference
                dp = (b1.position[0] - b2.position[0],
                      b1.position[1] - b2.position[1])
                dv = (b1.speed[0] - b2.speed[0],
                      b1.speed[1] - b2.speed[1])

                if dp[0] * dv[0] + dp[1] * dv[1] >= 0:
                    continue

                t, hit = self.ball_prediction(b1, b2)
                if hit and t < earliest_t:
                    earliest_t = t
                    collision_type = 'ball'
                    collision_data = (b1, b2)

        return earliest_t, collision_type, collision_data

    def resolve_wall_bounce(self, ball):
        """
        Resolve wall collision: invert speed and correct position.

        When a ball hits a wall, its velocity component perpendicular
        to the wall is inverted, and position is corrected to exact
        wall boundary.

        Args:
            ball (Ball): The ball that collided with wall.
        """
        r = ball.diameter / Decimal('2')
        vx, vy = ball.speed
        x, y = ball.position

        if abs(x) + r >= self.width - self.eps:
            vx = -vx
            if x > 0:
                x = self.width - r
            else:
                x = -(self.width - r)

        if abs(y) + r >= self.height - self.eps:
            vy = -vy
            if y > 0:
                y = self.height - r
            else:
                y = -(self.height - r)

        ball.speed = (vx, vy)
        ball.position = (x, y)

    def constrain_to_bounds(self, ball):
        """
        Force ball to stay within bounds after movement.

        Emergency safety function to prevent balls from escaping bounds.
        Should rarely be needed if CCD works correctly.

        Args:
            ball (Ball): Ball to constrain.

        !!!SAFETY!!!:
            This is a SAFETY NET. If called frequently, indicates
            a problem with collision detection.
        """
        x, y = ball.position
        vx, vy = ball.speed
        r = ball.diameter / Decimal('2')

        if x + r > self.width:
            x = self.width - r - self.eps
            vx = -abs(vx)
            print("Safety: constrained to bounds", ball)
        elif x - r < -self.width:
            x = -self.width + r + self.eps
            vx = abs(vx)
            print("Safety: constrained to bounds", ball)

        if y + r > self.height:
            y = self.height - r - self.eps
            vy = -abs(vy)
            print("Safety: constrained to bounds", ball)
        elif y - r < -self.height:
            y = -self.height + r + self.eps
            vy = abs(vy)
            print("Safety: constrained to bounds", ball)

        ball.position = (x, y)
        ball.speed = (vx, vy)

    def prediction(self, x, y, speed_x, speed_y, r):
        """
        Predict time until wall collision for a ball.

        Calculates when a ball moving at given velocity will hit a wall.
        Handles balls that are already touching or past the wall.

        Args:
            x (Decimal): Current X position in meters.
            y (Decimal): Current Y position in meters.
            speed_x (Decimal): X velocity component in m/s.
            speed_y (Decimal): Y velocity component in m/s.
            r (Decimal): Ball radius in meters.

        Returns:
            tuple: (time, wall_hit)
                - time (Decimal): Time until collision (0 if already touching)
                - wall_hit (bool): True if collision will occur
        """
        wall_hit = False
        min_time = self.LARGE_TIME

        if speed_x > 0:
            target = self.width - r
            if x >= target:
                #  collision NOW!
                return (Decimal('0'), True)
            min_time = (target - x) / speed_x
            wall_hit = True

        elif speed_x < 0:
            target = -self.width + r
            if x <= target:
                # collision NOW
                return (Decimal('0'), True)
            t = (target - x) / speed_x
            if t < min_time:
                min_time = t
                wall_hit = True

        if speed_y > 0:
            target = self.height - r
            if y >= target:
                # collision NOW
                return (Decimal('0'), True)
            t = (target - y) / speed_y
            if t < min_time:
                min_time = t
                wall_hit = True

        elif speed_y < 0:
            target = -self.height + r
            if y <= target:
                #  collision NOW
                return (Decimal('0'), True)
            t = (target - y) / speed_y
            if t < min_time:
                min_time = t
                wall_hit = True

        return (max(Decimal('0'), min_time), wall_hit)

    def ball_prediction(self, b1, b2):
        """
        Calculate time until collision between two balls.

        Solves quadratic equation for ball-to-ball collision:
        |P + V*t|^2 = (r1 + r2)^2
        Where P = position difference, V = velocity difference

        Args:
            b1 (Ball): First ball.
            b2 (Ball): Second ball.

        Returns:
            tuple: (time, hit)
                - time (Decimal): Time until collision (LARGE_TIME if none)
                - hit (bool): True if collision will occur
        """
        p1 = b1.position
        p2 = b2.position
        v1 = b1.speed
        v2 = b2.speed

        r1 = b1.diameter / Decimal('2')
        r2 = b2.diameter / Decimal('2')
        radius_sum = r1 + r2

        # position and velocity
        dp = (p1[0] - p2[0], p1[1] - p2[1])
        dv = (v1[0] - v2[0], v1[1] - v2[1])

        # |dp + dv*t|^2 = (r1 + r2)^2
        a = dv[0]**2 + dv[1]**2

        if a == Decimal('0'):
            return self.LARGE_TIME, False

        b = Decimal('2') * (dp[0] * dv[0] + dp[1] * dv[1])
        c = (dp[0]**2 + dp[1]**2) - radius_sum**2

        delta_sqrt = b**2 - Decimal('4') * a * c

        if delta_sqrt < Decimal('0'):
            return self.LARGE_TIME, False

        sqrt_disc = delta_sqrt.sqrt()
        t1 = (-b - sqrt_disc) / (Decimal('2') * a)
        t2 = (-b + sqrt_disc) / (Decimal('2') * a)

        if t1 >= Decimal('0'):
            return t1, True
        if t2 > Decimal('0'):
            return t2, True

        return self.LARGE_TIME, False

    def ball_crash(self, ball1, ball2):
        """
        Resolve elastic collision between two balls.

        Uses conservation of momentum and energy to calculate new velocities
        after collision. Implements standard 2D elastic collision formula.

        Args:
            ball1 (Ball): First ball in collision.
            ball2 (Ball): Second ball in collision.

        Formula:
            For elastic collision with masses m1, m2:
            v1_new = v1 - (2*m2/(m1+m2)) * dot/dist^2 * n
            v2_new = v2 + (2*m1/(m1+m2)) * dot/dist^2 * n
            where: dot = (v1-v2)·(p2-p1), n = (p2-p1), dist^2 = |p2-p1|^2
        """
        m1, m2 = ball1.weight, ball2.weight
        p1, p2 = ball1.position, ball2.position
        v1, v2 = ball1.speed, ball2.speed

        # vector from ball1 to ball2
        nx = p2[0] - p1[0]
        ny = p2[1] - p1[1]
        dist_sq = nx**2 + ny**2

        if dist_sq == Decimal('0'):
            return

        # Relative velocity
        dvx, dvy = v1[0] - v2[0], v1[1] - v2[1]

        # Dot product: (v1 - v2) * (p2 - p1)
        dot_product = dvx * nx + dvy * ny

        if dot_product <= Decimal('0'):
            return

        # Calculate new speeds from momentum and energy conservation
        # Formula derived from elastic collision equations
        common_factor = ((Decimal('2') * m2 / (m1 + m2)) *
                         (dot_product / dist_sq))

        v1x_new = v1[0] - common_factor * nx
        v1y_new = v1[1] - common_factor * ny

        common_factor2 = ((Decimal('2') * m1 / (m1 + m2)) *
                          (dot_product / dist_sq))

        v2x_new = v2[0] + common_factor2 * nx
        v2y_new = v2[1] + common_factor2 * ny

        ball1.speed = (v1x_new, v1y_new)
        ball2.speed = (v2x_new, v2y_new)

        # ===== SAFETY ===== #
        self.anti_stick(ball1, ball2)

    def anti_stick(self, ball1, ball2):
        """
        Prevent balls from sticking together after collision.

        If balls overlap slightly after collision (due to numerical errors),
        separates them proportionally to their masses.

        Args:
            ball1 (Ball): First ball.
            ball2 (Ball): Second ball.

        !!!SAFETY!!!::
            Only acts if balls are overlapping (distance < radius_sum).
            Separation is proportional to mass (heavier ball moves less).
        """
        p1_x, p1_y = ball1.position
        p2_x, p2_y = ball2.position
        dx, dy = p1_x - p2_x, p1_y - p2_y
        distance = (dx**2 + dy**2).sqrt()
        radius_sum = (ball1.diameter + ball2.diameter) / Decimal('2')

        if (distance + self.eps >= radius_sum or
                distance == Decimal('0') or
                distance < self.eps):
            return

        overlap = radius_sum - distance
        nx, ny = dx / distance, dy / distance

        m1, m2 = ball1.weight, ball2.weight
        ratio1 = m2 / (m1 + m2)
        ratio2 = m1 / (m1 + m2)

        ball1.position = (p1_x + nx * overlap * ratio1,
                          p1_y + ny * overlap * ratio1)
        ball2.position = (p2_x - nx * overlap * ratio2,
                          p2_y - ny * overlap * ratio2)

    def __str__(self):
        """
        String representation of the physics engine.

        Returns:
            str: Human-readable description of engine state.
        """
        return (f"PhysicEngine: {len(self.balls)} balls, "
                f"boundaries=±{self.width}m x ±{self.height}m")

    def __repr__(self):
        """
        Developer-friendly representation of the physics engine.

        Returns:
            str: Detailed representation suitable for debugging.
        """
        return (f"PhysicEngine(balls={len(self.balls)}, "
                f"ppm={self.ppm_dec}, "
                f"width={self.width!r}, "
                f"height={self.height!r})")
