from settings import *

class App():
    def __init__(self):
        #setup
        pygame.init()
        self.display_surface = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        self.clock = pygame.time.Clock()
        self.running = True

        self.init_win32()

        self.init_joys()
        self.joy = pygame.joystick.Joystick(0)

        self.main_font = pygame.font.SysFont("consolas", 18)

        self.sample_timer = 0.0

        self.telemetry_log = []

    def init_win32(self):
        if win32gui:
            # Pobierz "uchwyt" (hwnd) okna Pygame
            hwnd = pygame.display.get_wm_info()['window']
            
            # Użyj SetWindowPos, aby ustawić flagę HWND_TOPMOST
            win32gui.SetWindowPos(hwnd, 
                                 win32con.HWND_TOPMOST, 
                                 0, 0, 0, 0,  # Ignoruje pozycję i rozmiar (0,0,0,0)
                                 win32con.SWP_NOMOVE | win32con.SWP_NOSIZE)
            
    def save_telemetry_log(self):
        """Zapisuje zebrane dane telemetryczne do pliku JSON."""
        if not self.telemetry_log:
            print("No telemetry to save.")
            return

        log_dir = "telemetry_data"

        log_name = f"telemetry_log_{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.json"
        
        filename = os.path.join(log_dir, log_name)
        
        try:
            os.makedirs(log_dir, exist_ok=True)

            with open(filename, 'w') as f:
                json.dump(self.telemetry_log, f, indent=4)
            print(f"Correctly saved file in: {filename}")
        except IOError as e:
            print(f"Failed during saving the file {filename}: {e}")
        except Exception as e:
            print(f"Unexpected err during saving: {e}")

    def init_joys(self):
        pygame.joystick.init()
        if pygame.joystick.get_count() == 0:
            print("no controller available")
            sys.exit()

    def to_percent_inverted(self, value):
        return int((1 - ((value + 1) / 2)) * 100)


    def get_telemetry(self):

        timestamp = time.time()

        gas = self.to_percent_inverted(self.joy.get_axis(GAS_AXIS))
        brake = self.to_percent_inverted(self.joy.get_axis(BRAKE_AXIS))
        clutch = self.to_percent_inverted(self.joy.get_axis(CLUTCH_AXIS))

        
        log_entry = {
            "timestamp": timestamp,
            "gas": gas,
            "brake": brake,
            "clutch": clutch
        }
        
        self.telemetry_log.append(log_entry)

        GAS_DATA.append(gas)
        BRAKE_DATA.append(brake)
        CLUTCH_DATA.append(clutch)

        if len(GAS_DATA) > HISTORY_LEN:
            GAS_DATA.pop(0)
            BRAKE_DATA.pop(0)
            CLUTCH_DATA.pop(0)

    def draw_box(self):
        pygame.draw.line(self.display_surface, 
                         (100, 100, 100), 
                         (20, WINDOW_HEIGHT - 20), 
                         (WINDOW_WIDTH - 130, WINDOW_HEIGHT - 20), 
                         1)
        pygame.draw.line(self.display_surface, 
                         (100, 100, 100), 
                         (20, 20), 
                         (20, WINDOW_HEIGHT - 20), 
                         1)
        pygame.draw.line(self.display_surface, 
                         (100, 100, 100), 
                         (20, 20), 
                         (WINDOW_WIDTH - 130, 20), 
                         1)
        pygame.draw.line(self.display_surface, 
                         (100, 100, 100), 
                         (WINDOW_WIDTH - 130, 20), 
                         (WINDOW_WIDTH - 130, WINDOW_HEIGHT - 20), 
                         1)
        
    def draw_graph(self, data, color, offset_y):
        if len(data) < 2:
            return
        step = (WINDOW_WIDTH - 150) / (HISTORY_LEN - 1)
        points = []

        for i, val in enumerate(data):
            x = 20 + i * step
            y = (WINDOW_HEIGHT - 21) - val * (WINDOW_HEIGHT - 41) / 100
            points.append((x, y))
        pygame.draw.lines(self.display_surface, color, False, points, 2)

        label = f"{offset_y}:{data[-1]}%"
        txt = self.main_font.render(label, True, color)
        self.display_surface.blit(txt, (WINDOW_WIDTH - 110, 30 + list(["gas", "brake", "clutch"]).index(offset_y)*25))

    def run(self):
        while self.running:
            dt = self.clock.tick(200)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False

            self.sample_timer += dt

            while self.sample_timer > INTERVAL_MS:
                self.get_telemetry()
                self.sample_timer -= INTERVAL_MS
            
            self.display_surface.fill((20,20,20))
            self.draw_box()
            # self.get_telemetry()
            self.draw_graph(GAS_DATA, "green", "gas")
            self.draw_graph(BRAKE_DATA, "red", "brake")
            self.draw_graph(CLUTCH_DATA, "blue", "clutch")

            pygame.display.flip()
        
        self.save_telemetry_log()
        pygame.quit()

if __name__ == "__main__":
    app = App()
    app.run()

