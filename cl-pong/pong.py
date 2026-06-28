# pong.py - Step 2: Neurons drive the paddle

import cl

GAME_WIDTH    = 800
GAME_HEIGHT   = 600
BALL_SIZE     = 10
PADDLE_HEIGHT = 100
PADDLE_WIDTH  = 10
PADDLE_X      = 20

LEFT_CHANNELS  = list(range(1, 28))   # left half of MEA  → move up
RIGHT_CHANNELS = list(range(28, 63))  # right half of MEA → move down

class Ball:
    def __init__(self):
        self.x  = GAME_WIDTH // 2
        self.y  = GAME_HEIGHT // 2
        self.dx = 6
        self.dy = 4

    def update(self):
        self.x += self.dx
        self.y += self.dy

        if self.y <= 0 or self.y >= GAME_HEIGHT - BALL_SIZE:
            self.dy *= -1

    def is_past_paddle(self):
        return self.x <= 0

    def is_out_of_bounds(self):
        return self.x >= GAME_WIDTH

    def approaching_paddle(self):
        return self.x < GAME_WIDTH // 2 and self.dx < 0

class Paddle:
    def __init__(self):
        self.y = GAME_HEIGHT // 2 - PADDLE_HEIGHT // 2

    def move_up(self):
        self.y = max(0, self.y - 8)

    def move_down(self):
        self.y = min(GAME_HEIGHT - PADDLE_HEIGHT, self.y + 8)

    def hits_ball(self, ball):
        return (ball.x <= PADDLE_X + PADDLE_WIDTH and
                self.y <= ball.y <= self.y + PADDLE_HEIGHT)


if __name__ == '__main__':
    ball   = Ball()
    paddle = Paddle()
    score  = 0
    misses = 0

    stim_design = cl.StimDesign(160, -1.0, 160, 1.0)

    with cl.open() as neurons:
        for tick in neurons.loop(ticks_per_second=30, stop_after_seconds=30):

            # Count spikes on each side of the MEA
            left_spikes  = sum(1 for s in tick.analysis.spikes if s.channel in LEFT_CHANNELS)
            right_spikes = sum(1 for s in tick.analysis.spikes if s.channel in RIGHT_CHANNELS)

            # Neurons vote on paddle direction
            if left_spikes > right_spikes:
                paddle.move_up()
            elif right_spikes > left_spikes:
                paddle.move_down()

            # Move the ball
            ball.update()

            # Stimulate when ball is approaching — feedback signal
            if ball.approaching_paddle():
                if ball.y < paddle.y + PADDLE_HEIGHT // 2:
                    # ball is above paddle center → reward moving UP → stim left channels
                    neurons.stim(cl.ChannelSet(LEFT_CHANNELS), stim_design)
                else:
                    # ball is below paddle center → reward moving DOWN → stim right channels
                    neurons.stim(cl.ChannelSet(RIGHT_CHANNELS), stim_design)

            # Ball reached the paddle side
            if ball.is_past_paddle():
                if paddle.hits_ball(ball):
                    score += 1
                    ball.dx *= -1
                    print(f"Tick {tick.iteration:5d} | HIT!  Score={score}  Paddle.y={paddle.y}  Ball.y={ball.y:.0f}")
                else:
                    misses += 1
                    print(f"Tick {tick.iteration:5d} | MISS  Misses={misses}  Paddle.y={paddle.y}  Ball.y={ball.y:.0f}")
                ball.x  = GAME_WIDTH // 2
                ball.dx = 6

            if ball.is_out_of_bounds():
                ball.x  = GAME_WIDTH // 2
                ball.dx = -6

    print(f"\nFinal score — Hits: {score} | Misses: {misses}")