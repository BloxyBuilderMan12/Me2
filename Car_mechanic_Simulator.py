import math
import random

import pygame


SCREEN_WIDTH = 1100
SCREEN_HEIGHT = 720
WORLD_WIDTH = 1500
WORLD_HEIGHT = 1100
PLAYER_RADIUS = 16
PLAYER_SPEED = 260

ASPHALT = (57, 63, 65)
ASPHALT_LINE = (117, 121, 119)
FLOOR = (103, 108, 108)
FLOOR_LINE = (116, 121, 120)
YELLOW = (231, 184, 67)
WHITE = (244, 246, 244)

GARAGE_LEFT = 280
GARAGE_TOP = 210
GARAGE_WIDTH = 940
GARAGE_HEIGHT = 620
WALL_THICKNESS = 24
GARAGE_DOOR_WIDTH = 210
LIFT_CENTER_Y = 510

CAR_CATALOG = (
    ("Sedan sportowy", "Veloce GT", "Sedan", (255, 91, 39), "89 900 zł"),
    ("Pickup roboczy", "Ranger 4x4", "Pickup", (181, 179, 177), "124 900 zł"),
    ("Coupe miejskie", "Aqua E", "Coupe", (34, 157, 151), "109 900 zł"),
    ("Pickup terenowy", "Trail X", "Pickup", (158, 183, 199), "139 900 zł"),
    ("Hatchback", "Pop City", "Hatchback", (213, 72, 177), "69 900 zł"),
    ("Pickup cargo", "Cargo Pro", "Pickup", (242, 138, 12), "119 900 zł"),
)

REPAIR_ORDERS = (
    ("Anna Kowalska", "Veloce GT", "Sedan", "Silnik traci moc", "1 200 zł", (255, 91, 39)),
    ("Marek Nowak", "Ranger 4x4", "Pickup", "Wymiana oleju i filtrów", "850 zł", (181, 179, 177)),
    ("Ola Wiśniewska", "Aqua E", "Coupe", "Hamulce wymagają naprawy", "1 500 zł", (34, 157, 151)),
)

FLUID_SERVICES = (
    ("Płyn chłodniczy", (89, 190, 132), 22, 38, 68, 84),
    ("Płyn wspomagania kierownicy", (205, 113, 81), 22, 38, 68, 84),
)

ENGINE_REPAIR_PARTS = (
    "Filtr powietrza",
    "Filtr oleju",
    "Świece zapłonowe",
    "Cewki zapłonowe",
    "Pasek osprzętu",
    "Uszczelka pokrywy zaworów",
    "Serwo hamulcowe",
)

ORDER_REQUIRED_PARTS = (
    ("Filtr powietrza", "Świece zapłonowe", "Cewki zapłonowe"),
    ("Filtr powietrza", "Filtr oleju"),
    ("Serwo hamulcowe",),
)


class GarageGame:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Garaż samochodowy")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("arial", 22, bold=True)
        self.small_font = pygame.font.SysFont("arial", 16)
        self.engine_font = pygame.font.SysFont("arial", 9, bold=True)

        self.player_x = WORLD_WIDTH / 2
        self.player_y = 690
        self.camera_x = 0
        self.camera_y = 0
        self.running = True
        self.tablet_open = False
        self.phone_open = False
        self.tablet_button = pygame.Rect(SCREEN_WIDTH - 190, 8, 175, 42)
        self.tablet_close_button = pygame.Rect(855, 98, 135, 40)
        self.phone_button = pygame.Rect(SCREEN_WIDTH - 370, 8, 170, 42)
        self.phone_close_button = pygame.Rect(650, 59, 125, 36)
        self.order_buttons = [
            pygame.Rect(652, 251 + index * 158, 104, 38)
            for index in range(len(REPAIR_ORDERS))
        ]
        self.order_assignments = {}
        self.completed_orders = set()
        self.money = 0
        self.order_message = ""
        self.engine_view_order = None
        self.engine_zoom = 0.0
        self.hood_open = False
        self.scene_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.fluid_minigame_open = False
        self.fluid_index = 0
        self.fluid_stage = "suction"
        self.fluid_level = 100.0
        self.fluid_failed = False
        self.fluid_complete = False
        self.fluid_action_held = False
        self.fluid_status = ""
        self.engine_repair_open = False
        self.engine_repair_status = ""
        self.engine_selected_part = 0
        self.engine_parts_by_order = {}
        self.engine_part_rows = [
            pygame.Rect(158, 164 + index * 56, 344, 50)
            for index in range(len(ENGINE_REPAIR_PARTS))
        ]
        self.engine_disassemble_button = pygame.Rect(710, 445, 200, 46)
        self.engine_repair_button = pygame.Rect(540, 445, 170, 46)
        self.engine_replace_button = pygame.Rect(724, 445, 186, 46)

        lift_centers = (460, 750, 1040)
        self.lifts = [
            pygame.Rect(center_x - 78, LIFT_CENTER_Y - 112, 156, 224)
            for center_x in lift_centers
        ]

        self.equipment = [
            (pygame.Rect(340, 244, 200, 54), "workbench"),
            (pygame.Rect(960, 244, 200, 54), "workbench"),
            (pygame.Rect(304, 382, 48, 160), "shelf"),
            (pygame.Rect(1148, 382, 48, 160), "shelf"),
            (pygame.Rect(340, 720, 190, 54), "tires"),
            (pygame.Rect(970, 720, 190, 54), "shelf"),
        ]

        garage_right = GARAGE_LEFT + GARAGE_WIDTH
        garage_bottom = GARAGE_TOP + GARAGE_HEIGHT
        door_left = GARAGE_LEFT + (GARAGE_WIDTH - GARAGE_DOOR_WIDTH) // 2
        door_right = door_left + GARAGE_DOOR_WIDTH
        wall_y = garage_bottom - WALL_THICKNESS
        self.walls = [
            pygame.Rect(GARAGE_LEFT, GARAGE_TOP, GARAGE_WIDTH, WALL_THICKNESS),
            pygame.Rect(GARAGE_LEFT, GARAGE_TOP, WALL_THICKNESS, GARAGE_HEIGHT),
            pygame.Rect(
                garage_right - WALL_THICKNESS,
                GARAGE_TOP,
                WALL_THICKNESS,
                GARAGE_HEIGHT,
            ),
            pygame.Rect(
                GARAGE_LEFT,
                wall_y,
                door_left - GARAGE_LEFT,
                WALL_THICKNESS,
            ),
            pygame.Rect(
                door_right,
                wall_y,
                garage_right - door_right,
                WALL_THICKNESS,
            ),
        ]

        self.obstacles = list(self.lifts)
        self.obstacles.extend(rect for rect, _ in self.equipment)
        self.obstacles.extend(self.walls)

    def _circle_hits_rect(self, x, y, rect):
        nearest_x = max(rect.left, min(x, rect.right))
        nearest_y = max(rect.top, min(y, rect.bottom))
        dx = x - nearest_x
        dy = y - nearest_y
        return dx * dx + dy * dy < PLAYER_RADIUS * PLAYER_RADIUS

    def _can_stand_at(self, x, y):
        if not (
            PLAYER_RADIUS <= x <= WORLD_WIDTH - PLAYER_RADIUS
            and PLAYER_RADIUS <= y <= WORLD_HEIGHT - PLAYER_RADIUS
        ):
            return False
        return not any(self._circle_hits_rect(x, y, rect) for rect in self.obstacles)

    def _move_player(self, dx, dy):
        next_x = self.player_x + dx
        if self._can_stand_at(next_x, self.player_y):
            self.player_x = next_x

        next_y = self.player_y + dy
        if self._can_stand_at(self.player_x, next_y):
            self.player_y = next_y

    def _update_camera(self):
        self.camera_x = max(
            0, min(self.player_x - SCREEN_WIDTH / 2, WORLD_WIDTH - SCREEN_WIDTH)
        )
        self.camera_y = max(
            0, min(self.player_y - SCREEN_HEIGHT * 0.72, WORLD_HEIGHT - SCREEN_HEIGHT)
        )

    def _screen_rect(self, rect):
        return rect.move(-round(self.camera_x), -round(self.camera_y))

    def _screen_point(self, x, y):
        return round(x - self.camera_x), round(y - self.camera_y)

    def _draw_floor(self):
        self.screen.fill(ASPHALT)

        for side_x in (35, WORLD_WIDTH - 225):
            for y in (270, 410, 550, 690, 830):
                stall = self._screen_rect(pygame.Rect(side_x, y, 190, 105))
                pygame.draw.line(
                    self.screen, ASPHALT_LINE, stall.topleft,
                    (stall.left, stall.bottom), 2
                )
                pygame.draw.line(
                    self.screen, ASPHALT_LINE, stall.topright,
                    (stall.right, stall.bottom), 2
                )
                pygame.draw.line(
                    self.screen, ASPHALT_LINE, stall.topleft, stall.topright, 2
                )

        door_left = GARAGE_LEFT + (GARAGE_WIDTH - GARAGE_DOOR_WIDTH) // 2
        door_right = door_left + GARAGE_DOOR_WIDTH
        for x in (door_left, door_right):
            start = self._screen_point(x, GARAGE_TOP + GARAGE_HEIGHT)
            end = self._screen_point(x, WORLD_HEIGHT)
            pygame.draw.line(self.screen, YELLOW, start, end, 2)
        for y in range(GARAGE_TOP + GARAGE_HEIGHT + 12, WORLD_HEIGHT, 64):
            pygame.draw.line(
                self.screen,
                ASPHALT_LINE,
                self._screen_point(WORLD_WIDTH / 2, y),
                self._screen_point(WORLD_WIDTH / 2, y + 28),
                3,
            )

        garage_floor = pygame.Rect(
            GARAGE_LEFT + WALL_THICKNESS,
            GARAGE_TOP + WALL_THICKNESS,
            GARAGE_WIDTH - WALL_THICKNESS * 2,
            GARAGE_HEIGHT - WALL_THICKNESS * 2,
        )
        pygame.draw.rect(self.screen, FLOOR, self._screen_rect(garage_floor))
        for x in range(garage_floor.left, garage_floor.right, 60):
            screen_x = round(x - self.camera_x)
            pygame.draw.line(
                self.screen,
                FLOOR_LINE,
                (screen_x, round(garage_floor.top - self.camera_y)),
                (screen_x, round(garage_floor.bottom - self.camera_y)),
            )
        for y in range(garage_floor.top, garage_floor.bottom, 60):
            screen_y = round(y - self.camera_y)
            pygame.draw.line(
                self.screen,
                FLOOR_LINE,
                (round(garage_floor.left - self.camera_x), screen_y),
                (round(garage_floor.right - self.camera_x), screen_y),
            )

    def _draw_lifts(self):
        for index, lift in enumerate(self.lifts, start=1):
            area = self._screen_rect(lift)
            pygame.draw.rect(self.screen, (73, 79, 80), area, border_radius=5)
            pygame.draw.rect(self.screen, YELLOW, area, 3, border_radius=5)
            for rail_x in (area.left + 12, area.right - 22):
                rail = pygame.Rect(rail_x, area.top + 10, 10, area.height - 20)
                pygame.draw.rect(self.screen, (158, 163, 159), rail, border_radius=3)
                pygame.draw.line(
                    self.screen, (196, 199, 193),
                    (rail.centerx, rail.top + 12), (rail.centerx, rail.bottom - 12), 2
                )
            label = self.small_font.render("PODNOŚNIK {}".format(index), True, WHITE)
            self.screen.blit(
                label,
                label.get_rect(midbottom=(area.centerx, area.top - 5)),
            )

    def _draw_catalog_car(
        self, center, color, vehicle_type, scale=1.0, hood_progress=0.0
    ):
        body_width = round(50 * scale)
        body_height = round(86 * scale)
        radius = round(12 * scale)
        body = pygame.Rect(
            center[0] - body_width // 2,
            center[1] - body_height // 2,
            body_width,
            body_height,
        )
        pygame.draw.rect(
            self.screen, (18, 25, 30), body.move(3, 4), border_radius=radius
        )

        wheel_width = round(8 * scale)
        wheel_height = round(17 * scale)
        for wheel_y in (
            body.top + round(17 * scale),
            body.bottom - round(34 * scale),
        ):
            pygame.draw.rect(
                self.screen, (20, 23, 25),
                (body.left - 4, wheel_y, wheel_width, wheel_height), border_radius=5
            )
            pygame.draw.rect(
                self.screen, (20, 23, 25),
                (body.right - 4, wheel_y, wheel_width, wheel_height), border_radius=5
            )

        pygame.draw.rect(self.screen, color, body, border_radius=radius)
        pygame.draw.rect(self.screen, (225, 229, 226), body, 2, border_radius=radius)
        if hood_progress > 0:
            engine_bay = pygame.Rect(
                body.left + round(7 * scale),
                body.top + round(6 * scale),
                body.width - round(14 * scale),
                round(34 * scale),
            )
            pygame.draw.rect(self.screen, (36, 44, 47), engine_bay, border_radius=4)

            radiator = pygame.Rect(
                engine_bay.left + 3,
                engine_bay.top + 2,
                engine_bay.width - 6,
                max(4, round(5 * scale)),
            )
            pygame.draw.rect(self.screen, (159, 170, 168), radiator, border_radius=2)
            for x in range(radiator.left + 3, radiator.right - 2, max(3, round(4 * scale))):
                pygame.draw.line(
                    self.screen, (75, 91, 94),
                    (x, radiator.top + 1), (x, radiator.bottom - 1), 1
                )
            engine_block = pygame.Rect(
                engine_bay.left + round(engine_bay.width * 0.29),
                engine_bay.top + round(engine_bay.height * 0.24),
                round(engine_bay.width * 0.42),
                round(engine_bay.height * 0.55),
            )
            pygame.draw.rect(self.screen, (78, 88, 91), engine_block, border_radius=4)
            engine_cover = engine_block.inflate(-round(5 * scale), -round(6 * scale))
            pygame.draw.rect(self.screen, (137, 147, 145), engine_cover, border_radius=3)
            pygame.draw.rect(
                self.screen, (190, 195, 185), engine_cover, 1, border_radius=3
            )
            engine_label = self.engine_font.render("V6", True, (230, 230, 215))
            self.screen.blit(engine_label, engine_label.get_rect(center=engine_cover.center))
            for cylinder_x in range(
                engine_cover.left + 3,
                engine_cover.right - 2,
                max(4, round(5 * scale)),
            ):
                pygame.draw.line(
                    self.screen, (65, 75, 78),
                    (cylinder_x, engine_cover.top + 2),
                    (cylinder_x, engine_cover.bottom - 2), 1
                )
            pygame.draw.line(
                self.screen, (66, 77, 80),
                (engine_cover.left + 3, engine_cover.top + 2),
                (engine_cover.centerx, engine_cover.bottom - 3), 1
            )
            pygame.draw.line(
                self.screen, (66, 77, 80),
                (engine_cover.right - 3, engine_cover.top + 2),
                (engine_cover.centerx, engine_cover.bottom - 3), 1
            )
            for hose_y in (engine_block.top + 3, engine_block.bottom - 3):
                pygame.draw.line(
                    self.screen, (206, 117, 60),
                    (engine_block.left - 3, hose_y),
                    (engine_block.right + 3, hose_y), max(1, round(scale))
                )

            air_filter = pygame.Rect(
                engine_bay.left + 2,
                engine_bay.top + round(engine_bay.height * 0.30),
                round(engine_bay.width * 0.25),
                round(engine_bay.height * 0.35),
            )
            pygame.draw.rect(self.screen, (54, 72, 81), air_filter, border_radius=3)
            pygame.draw.rect(self.screen, (157, 170, 168), air_filter, 1, border_radius=3)
            for y in range(
                air_filter.top + 3, air_filter.bottom - 1, max(3, round(4 * scale))
            ):
                pygame.draw.line(
                    self.screen, (117, 135, 137),
                    (air_filter.left + 2, y), (air_filter.right - 2, y), 1
                )

            fuse_box = pygame.Rect(
                engine_bay.left + round(engine_bay.width * 0.75),
                engine_bay.top + round(engine_bay.height * 0.50),
                round(engine_bay.width * 0.22),
                round(engine_bay.height * 0.22),
            )
            pygame.draw.rect(self.screen, (48, 57, 61), fuse_box, border_radius=2)
            fuse_colors = ((231, 82, 70), (231, 183, 63), (71, 154, 198))
            for fuse_index, fuse_color in enumerate(fuse_colors):
                fuse_x = fuse_box.left + 2 + fuse_index * max(3, round(3 * scale))
                pygame.draw.rect(
                    self.screen, fuse_color,
                    (fuse_x, fuse_box.top + 2, max(2, round(2 * scale)), round(4 * scale)),
                    border_radius=1,
                )

            brake_servo_center = (
                engine_bay.left + round(engine_bay.width * 0.13),
                engine_bay.top + round(engine_bay.height * 0.82),
            )
            pygame.draw.circle(
                self.screen, (124, 134, 133), brake_servo_center, max(4, round(6 * scale))
            )
            pygame.draw.circle(
                self.screen, (202, 207, 199), brake_servo_center,
                max(2, round(3 * scale)), 1
            )

            coolant_center = (
                engine_bay.left + round(engine_bay.width * 0.86),
                engine_bay.top + round(engine_bay.height * 0.20),
            )
            pygame.draw.circle(
                self.screen, (119, 196, 218), coolant_center, max(4, round(5 * scale))
            )
            pygame.draw.circle(
                self.screen, (221, 241, 238), coolant_center,
                max(2, round(2 * scale)), 1
            )

            pygame.draw.circle(
                self.screen, (104, 183, 129),
                (
                    engine_bay.left + round(engine_bay.width * 0.86),
                    engine_bay.top + round(engine_bay.height * 0.82),
                ),
                max(4, round(5 * scale)),
            )
            pygame.draw.circle(
                self.screen, (211, 226, 190),
                (
                    engine_bay.left + round(engine_bay.width * 0.86),
                    engine_bay.top + round(engine_bay.height * 0.82),
                ),
                max(2, round(2 * scale)), 1
            )

            hood_rect = pygame.Rect(
                body.left + round(7 * scale),
                body.top - round(hood_progress * 24 * scale),
                body.width - round(14 * scale),
                round(18 * scale),
            )
            pygame.draw.rect(
                self.screen, color, hood_rect, border_radius=round(4 * scale)
            )
            pygame.draw.rect(
                self.screen, (225, 229, 226), hood_rect, 1, border_radius=round(4 * scale)
            )
            for support_x in (engine_bay.left + 3, engine_bay.right - 3):
                pygame.draw.line(
                    self.screen, (203, 207, 197),
                    (support_x, engine_bay.top + 2),
                    (hood_rect.centerx, hood_rect.bottom), 2
                )
        else:
            windshield = pygame.Rect(
                body.left + round(7 * scale),
                body.top + round(13 * scale),
                body.width - round(14 * scale),
                round(17 * scale),
            )
            pygame.draw.rect(
                self.screen, (39, 57, 69), windshield, border_radius=round(5 * scale)
            )

        if vehicle_type == "Pickup":
            cargo_bed = pygame.Rect(
                body.left + round(7 * scale),
                body.top + round(36 * scale),
                body.width - round(14 * scale),
                round(25 * scale),
            )
            pygame.draw.rect(self.screen, (65, 75, 81), cargo_bed, border_radius=3)
            pygame.draw.rect(self.screen, (190, 198, 197), cargo_bed, 1, border_radius=3)
            for y in range(cargo_bed.top + 5, cargo_bed.bottom, 9):
                pygame.draw.line(
                    self.screen, (116, 128, 130),
                    (cargo_bed.left + 3, y), (cargo_bed.right - 3, y), 1
                )
        else:
            rear_window = pygame.Rect(
                body.left + round(8 * scale),
                body.bottom - round(28 * scale),
                body.width - round(16 * scale),
                round(16 * scale),
            )
            pygame.draw.rect(
                self.screen, (39, 57, 69), rear_window, border_radius=round(5 * scale)
            )
            pygame.draw.line(
                self.screen, (215, 221, 218),
                (body.left + round(5 * scale), body.centery),
                (body.right - round(5 * scale), body.centery), 2
            )

        for light_x in (
            body.left + round(8 * scale),
            body.right - round(13 * scale),
        ):
            pygame.draw.rect(
                self.screen, (255, 231, 159),
                (light_x, body.top + 3, round(5 * scale), round(4 * scale)),
                border_radius=3
            )

    def _draw_accepted_orders(self):
        for order_index, lift_index in self.order_assignments.items():
            if order_index in self.completed_orders:
                continue
            _, _, vehicle_type, _, _, color = REPAIR_ORDERS[order_index]
            lift = self.lifts[lift_index]
            center = self._screen_point(lift.centerx, lift.centery)
            hood_progress = self.engine_zoom if order_index == self.engine_view_order else 0.0
            self._draw_catalog_car(
                center, color, vehicle_type, scale=1.65, hood_progress=hood_progress
            )

    def _nearest_repair_order(self):
        nearest_index = None
        nearest_distance = 190
        for order_index, lift_index in self.order_assignments.items():
            if order_index in self.completed_orders:
                continue
            lift = self.lifts[lift_index]
            dx = self.player_x - lift.centerx
            dy = self.player_y - lift.centery
            distance = math.sqrt(dx * dx + dy * dy)
            if distance <= nearest_distance:
                nearest_index = order_index
                nearest_distance = distance
        return nearest_index

    def _draw_tablet_button(self):
        hovered = self.tablet_button.collidepoint(pygame.mouse.get_pos())
        fill = (63, 91, 101) if hovered or self.tablet_open else (39, 54, 61)
        pygame.draw.rect(self.screen, fill, self.tablet_button, border_radius=8)
        pygame.draw.rect(self.screen, (103, 189, 195), self.tablet_button, 2, border_radius=8)

        icon = self.tablet_button.inflate(-137, -12)
        pygame.draw.rect(self.screen, (183, 222, 222), icon, 2, border_radius=3)
        pygame.draw.circle(self.screen, (183, 222, 222), (icon.centerx, icon.bottom - 3), 1)
        label = self.small_font.render("TABLET [TAB]", True, WHITE)
        self.screen.blit(label, (self.tablet_button.left + 43, self.tablet_button.centery - 8))

    def _draw_phone_button(self):
        hovered = self.phone_button.collidepoint(pygame.mouse.get_pos())
        fill = (63, 91, 101) if hovered or self.phone_open else (39, 54, 61)
        pygame.draw.rect(self.screen, fill, self.phone_button, border_radius=8)
        pygame.draw.rect(self.screen, (103, 189, 195), self.phone_button, 2, border_radius=8)

        icon = self.phone_button.inflate(-142, -12)
        pygame.draw.rect(self.screen, (183, 222, 222), icon, 2, border_radius=4)
        pygame.draw.circle(self.screen, (183, 222, 222), (icon.centerx, icon.bottom - 3), 1)
        label = self.small_font.render("TELEFON [P]", True, WHITE)
        self.screen.blit(label, (self.phone_button.left + 37, self.phone_button.centery - 8))

    def _accept_order(self, order_index):
        if order_index in self.order_assignments:
            return

        occupied_lifts = {
            lift_index
            for accepted_index, lift_index in self.order_assignments.items()
            if accepted_index not in self.completed_orders
        }
        for lift_index in range(len(self.lifts)):
            if lift_index not in occupied_lifts:
                self.order_assignments[order_index] = lift_index
                self.engine_parts_by_order[order_index] = [
                    {
                        "name": name,
                        "rust": random.randint(8, 88),
                        "disassembled": False,
                        "action": None,
                        "quality": None,
                    }
                    for name in ORDER_REQUIRED_PARTS[order_index]
                ]
                self.order_message = ""
                return

        self.order_message = "Brak wolnego podnośnika."

    def _engine_order_ready(self, order_index):
        parts = self.engine_parts_by_order.get(order_index)
        return parts is not None and all(part["action"] is not None for part in parts)

    def _complete_order(self, order_index):
        if order_index in self.completed_orders:
            return
        if not self._engine_order_ready(order_index):
            self.order_message = "Napraw wszystkie wymagane części przed zakończeniem."
            return

        reward = int(REPAIR_ORDERS[order_index][4].replace(" zł", "").replace(" ", ""))
        self.completed_orders.add(order_index)
        self.money += reward
        self.order_message = "Zlecenie zakończone. Otrzymujesz {} zł.".format(
            "{:,}".format(reward).replace(",", " ")
        )

    def _handle_phone_order_click(self, order_index):
        if order_index not in self.order_assignments:
            self._accept_order(order_index)
        elif order_index not in self.completed_orders:
            self._complete_order(order_index)

    def _selected_engine_part(self):
        return self.engine_parts_by_order[self.engine_view_order][self.engine_selected_part]

    def _disassemble_engine_part(self):
        part = self._selected_engine_part()
        if part["action"] is not None or part["disassembled"]:
            return
        part["disassembled"] = True
        self.engine_repair_status = "{} odkręcono.".format(part["name"])

    def _finish_engine_part(self, replace_part):
        part = self._selected_engine_part()
        if not part["disassembled"] or part["action"] is not None:
            return

        if replace_part:
            part["rust"] = 0
            part["quality"] = 100
            part["action"] = "wymieniono"
            self.engine_repair_status = "{} wymieniono. Jakość: 100%.".format(
                part["name"]
            )
        else:
            part["rust"] = round(part["rust"] * 0.35)
            part["quality"] = 100 - part["rust"]
            part["action"] = "naprawiono"
            self.engine_repair_status = "{} naprawiono. Jakość: {}%.".format(
                part["name"], part["quality"]
            )

        if all(
            item["action"] is not None
            for item in self.engine_parts_by_order[self.engine_view_order]
        ):
            self.engine_repair_status = "Wymagane części gotowe. Średnia jakość: {}%.".format(
                round(
                    sum(
                        item["quality"]
                        for item in self.engine_parts_by_order[self.engine_view_order]
                    )
                    / len(self.engine_parts_by_order[self.engine_view_order])
                )
            )

    def _handle_engine_repair_click(self, position):
        for index, row in enumerate(self.engine_part_rows):
            if row.collidepoint(position):
                self.engine_selected_part = index
                return

        if self.engine_disassemble_button.collidepoint(position):
            self._disassemble_engine_part()
        elif self.engine_repair_button.collidepoint(position):
            self._finish_engine_part(replace_part=False)
        elif self.engine_replace_button.collidepoint(position):
            self._finish_engine_part(replace_part=True)

    def _draw_phone(self):
        shade = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        shade.fill((5, 9, 12, 175))
        self.screen.blit(shade, (0, 0))

        shell = pygame.Rect(300, 35, 500, 650)
        pygame.draw.rect(self.screen, (19, 25, 29), shell, border_radius=38)
        pygame.draw.rect(self.screen, (113, 137, 143), shell, 3, border_radius=38)
        screen_rect = shell.inflate(-16, -16)
        pygame.draw.rect(self.screen, (29, 40, 45), screen_rect, border_radius=30)
        pygame.draw.rect(
            self.screen, (15, 21, 24), pygame.Rect(500, 43, 100, 13), border_radius=7
        )

        title = self.font.render("SERWIS+", True, WHITE)
        self.screen.blit(title, (330, 65))
        accepted_count = len(self.order_assignments)
        active_count = accepted_count - len(self.completed_orders)
        subtitle = self.small_font.render(
            "Nowe: {}  aktywne: {}  zakończone: {}".format(
                len(REPAIR_ORDERS) - accepted_count,
                active_count,
                len(self.completed_orders),
            ),
            True,
            (167, 193, 195),
        )
        self.screen.blit(subtitle, (330, 101))
        balance = self.small_font.render(
            "Saldo warsztatu: {} zł".format("{:,}".format(self.money).replace(",", " ")),
            True,
            (238, 195, 100),
        )
        self.screen.blit(balance, (330, 126))

        pygame.draw.rect(
            self.screen, (66, 83, 90), self.phone_close_button, border_radius=8
        )
        pygame.draw.rect(
            self.screen, (137, 165, 169), self.phone_close_button, 1, border_radius=8
        )
        close_label = self.small_font.render("[P] ZAMKNIJ", True, WHITE)
        self.screen.blit(
            close_label, close_label.get_rect(center=self.phone_close_button.center)
        )

        for index, (customer, model, _, problem, reward, _) in enumerate(REPAIR_ORDERS):
            card = pygame.Rect(328, 162 + index * 158, 444, 144)
            pygame.draw.rect(self.screen, (42, 55, 61), card, border_radius=13)
            pygame.draw.rect(self.screen, (76, 100, 105), card, 1, border_radius=13)

            customer_text = self.small_font.render(customer, True, WHITE)
            vehicle_text = self.small_font.render(
                "Pojazd: {}".format(model), True, (164, 186, 188)
            )
            problem_text = self.small_font.render(problem, True, (213, 220, 216))
            reward_text = self.small_font.render(
                "Wynagrodzenie: {}".format(reward), True, (238, 195, 100)
            )
            self.screen.blit(customer_text, (card.left + 14, card.top + 11))
            self.screen.blit(vehicle_text, (card.left + 14, card.top + 36))
            self.screen.blit(problem_text, (card.left + 14, card.top + 63))
            self.screen.blit(reward_text, (card.left + 14, card.top + 105))

            accepted = index in self.order_assignments
            completed = index in self.completed_orders
            ready_to_finish = accepted and not completed and self._engine_order_ready(index)
            if completed:
                button_label = "GOTOWE"
                button_color = (57, 91, 73)
            elif ready_to_finish:
                button_label = "ZAKOŃCZ"
                button_color = (53, 105, 78)
            elif accepted:
                button_label = "W TRAKCIE"
                button_color = (66, 79, 83)
            else:
                button_label = "PRZYJMIJ"
                button_color = (144, 105, 45)
            pygame.draw.rect(
                self.screen, button_color, self.order_buttons[index], border_radius=8
            )
            pygame.draw.rect(
                self.screen, (177, 195, 174), self.order_buttons[index], 1, border_radius=8
            )
            button_text = self.small_font.render(button_label, True, WHITE)
            self.screen.blit(
                button_text, button_text.get_rect(center=self.order_buttons[index].center)
            )
            if accepted:
                if completed:
                    lift_label = "ZLECENIE WYKONANE"
                else:
                    lift_number = self.order_assignments[index] + 1
                    parts_done = sum(
                        part["action"] is not None
                        for part in self.engine_parts_by_order[index]
                    )
                    lift_label = "P{}  {}/{} CZĘŚCI".format(
                        lift_number,
                        parts_done,
                        len(self.engine_parts_by_order[index]),
                    )
                lift_text = self.small_font.render(lift_label, True, (165, 211, 177))
                self.screen.blit(
                    lift_text,
                    lift_text.get_rect(
                        midright=(self.order_buttons[index].right, card.bottom - 5)
                    ),
                )

        if self.order_message:
            message = self.small_font.render(self.order_message, True, (245, 164, 120))
            self.screen.blit(message, message.get_rect(center=(SCREEN_WIDTH // 2, 649)))

    def _draw_tablet(self):
        shade = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        shade.fill((5, 9, 12, 175))
        self.screen.blit(shade, (0, 0))

        shell = pygame.Rect(75, 58, 950, 635)
        pygame.draw.rect(self.screen, (20, 27, 31), shell, border_radius=28)
        pygame.draw.rect(self.screen, (112, 137, 143), shell, 3, border_radius=28)
        screen_rect = shell.inflate(-22, -22)
        pygame.draw.rect(self.screen, (28, 38, 43), screen_rect, border_radius=19)

        header = pygame.Rect(105, 88, 890, 62)
        pygame.draw.rect(self.screen, (38, 53, 59), header, border_radius=12)
        title = self.font.render("SALON SAMOCHODOWY", True, WHITE)
        self.screen.blit(title, (header.left + 20, header.top + 7))
        subtitle = self.small_font.render("Wybierz model i sprawdź ofertę", True, (167, 193, 195))
        self.screen.blit(subtitle, (header.left + 22, header.top + 36))

        pygame.draw.rect(
            self.screen, (66, 83, 90), self.tablet_close_button, border_radius=8
        )
        pygame.draw.rect(
            self.screen, (137, 165, 169), self.tablet_close_button, 1, border_radius=8
        )
        close_label = self.small_font.render("ZAMKNIJ  [TAB]", True, WHITE)
        self.screen.blit(close_label, close_label.get_rect(center=self.tablet_close_button.center))

        card_width = 270
        card_height = 222
        card_gap = 18
        first_x = (SCREEN_WIDTH - (card_width * 3 + card_gap * 2)) // 2
        for index, (name, model, vehicle_type, color, price) in enumerate(CAR_CATALOG):
            row, column = divmod(index, 3)
            card = pygame.Rect(
                first_x + column * (card_width + card_gap),
                164 + row * (card_height + 16),
                card_width,
                card_height,
            )
            pygame.draw.rect(self.screen, (42, 55, 61), card, border_radius=13)
            pygame.draw.rect(self.screen, (76, 100, 105), card, 1, border_radius=13)

            self._draw_catalog_car(
                (card.centerx, card.top + 59), color, vehicle_type
            )
            name_text = self.small_font.render(name, True, WHITE)
            model_text = self.small_font.render(
                "{}  /  {}".format(model, vehicle_type), True, (164, 186, 188)
            )
            price_text = self.small_font.render(price, True, (238, 195, 100))
            self.screen.blit(name_text, name_text.get_rect(center=(card.centerx, card.top + 122)))
            self.screen.blit(model_text, model_text.get_rect(center=(card.centerx, card.top + 147)))
            self.screen.blit(price_text, price_text.get_rect(center=(card.centerx, card.top + 184)))

    def _draw_equipment(self):
        for rect, kind in self.equipment:
            area = self._screen_rect(rect)
            if kind == "workbench":
                pygame.draw.rect(self.screen, (79, 58, 43), area, border_radius=5)
                pygame.draw.rect(self.screen, (151, 119, 83), area, 4, border_radius=5)
                for x in range(area.left + 18, area.right - 12, 38):
                    pygame.draw.line(
                        self.screen, (184, 154, 117),
                        (x, area.top + 10), (x, area.bottom - 10), 2
                    )
            elif kind == "shelf":
                pygame.draw.rect(self.screen, (68, 75, 76), area, border_radius=4)
                pygame.draw.rect(self.screen, (157, 165, 160), area, 3, border_radius=4)
                for y in range(area.top + 42, area.bottom, 48):
                    pygame.draw.line(
                        self.screen, (190, 175, 133),
                        (area.left + 7, y), (area.right - 7, y), 4
                    )
            elif kind == "tires":
                pygame.draw.rect(self.screen, (67, 70, 70), area, border_radius=5)
                for x in range(area.left + 35, area.right - 20, 54):
                    center = (x, area.centery)
                    pygame.draw.circle(self.screen, (29, 31, 31), center, 22)
                    pygame.draw.circle(self.screen, (112, 115, 113), center, 12, 3)
            else:
                pygame.draw.rect(self.screen, (186, 178, 147), area, border_radius=5)
                pygame.draw.rect(self.screen, (83, 87, 85), area, 3, border_radius=5)

    def _draw_walls(self):
        wall_color = (64, 69, 69)
        for wall in self.walls:
            pygame.draw.rect(self.screen, wall_color, self._screen_rect(wall))

        sign = self._screen_rect(
            pygame.Rect(WORLD_WIDTH // 2 - 132, GARAGE_TOP + 3, 264, 18)
        )
        pygame.draw.rect(self.screen, (92, 103, 103), sign, border_radius=3)
        label = self.small_font.render("SERWIS SAMOCHODOWY", True, WHITE)
        self.screen.blit(label, label.get_rect(center=sign.center))

        door_y = GARAGE_TOP + GARAGE_HEIGHT - WALL_THICKNESS // 2
        door_left = GARAGE_LEFT + (GARAGE_WIDTH - GARAGE_DOOR_WIDTH) // 2
        threshold = self._screen_rect(
            pygame.Rect(door_left, door_y - 4, GARAGE_DOOR_WIDTH, 8)
        )
        pygame.draw.rect(self.screen, (174, 178, 171), threshold)

    def _draw_player(self):
        center = self._screen_point(self.player_x, self.player_y)
        pygame.draw.circle(self.screen, (49, 53, 54), (center[0] + 3, center[1] + 4), 19)
        pygame.draw.circle(self.screen, WHITE, center, PLAYER_RADIUS)
        pygame.draw.circle(self.screen, (191, 204, 207), center, PLAYER_RADIUS, 2)
        pygame.draw.circle(
            self.screen, (255, 255, 255),
            (center[0] - 5, center[1] - 6), 4
        )

    def _draw_repair_hint(self):
        if self._nearest_repair_order() is None:
            return

        text = self.small_font.render("E - PODNIEŚ MASKĘ", True, WHITE)
        position = self._screen_point(self.player_x, self.player_y + 38)
        box = text.get_rect(midtop=position).inflate(18, 10)
        pygame.draw.rect(self.screen, (31, 43, 47), box, border_radius=7)
        pygame.draw.rect(self.screen, (111, 174, 166), box, 1, border_radius=7)
        self.screen.blit(text, text.get_rect(center=box.center))

    def _draw_hud(self):
        panel = pygame.Surface((SCREEN_WIDTH, 58), pygame.SRCALPHA)
        panel.fill((28, 33, 34, 220))
        self.screen.blit(panel, (0, 0))
        title = self.font.render("GARAŻ  /  WARSZTAT", True, WHITE)
        controls = self.small_font.render(
            "WASD / strzałki - ruch   P - telefon   TAB - tablet   E - maska   ESC - wyjście",
            True,
            (210, 216, 212),
        )
        self.screen.blit(title, (20, 8))
        self.screen.blit(controls, (22, 35))

        location = self.small_font.render(
            "POZYCJA  {:04d} : {:04d}".format(int(self.player_x), int(self.player_y)),
            True,
            (220, 191, 112),
        )
        self.screen.blit(location, location.get_rect(topright=(SCREEN_WIDTH - 380, 22)))
        self._draw_phone_button()
        self._draw_tablet_button()

    def _draw(self):
        if self.engine_view_order is not None:
            self._draw_engine_camera()
            return

        self._update_camera()
        self._draw_garage_scene()
        self._draw_hud()
        if self.tablet_open:
            self._draw_tablet()
        elif self.phone_open:
            self._draw_phone()
        pygame.display.flip()

    def _draw_garage_scene(self):
        self._draw_floor()
        self._draw_lifts()
        self._draw_accepted_orders()
        self._draw_equipment()
        self._draw_walls()
        self._draw_player()

        if self.engine_view_order is None:
            self._draw_repair_hint()

    def _draw_engine_parts_panel(self):
        panel = pygame.Rect(690, 86, 390, 590)
        pygame.draw.rect(self.screen, (22, 32, 37), panel, border_radius=18)
        pygame.draw.rect(self.screen, (106, 145, 149), panel, 2, border_radius=18)

        title = self.font.render("KOMORA SILNIKA", True, WHITE)
        self.screen.blit(title, (panel.left + 18, panel.top + 16))
        subtitle = self.small_font.render(
            "Elementy pod maską", True, (167, 193, 195)
        )
        self.screen.blit(subtitle, (panel.left + 20, panel.top + 46))

        components = (
            ("Silnik V6", (137, 147, 145)),
            ("Filtr powietrza", (77, 104, 119)),
            ("Bezpieczniki", (226, 172, 65)),
            ("Serwo hamulcowe", (154, 164, 162)),
            ("Zbiornik płynu chłodniczego", (119, 196, 218)),
            ("Zbiornik płynu wspomagania kierownicy", (104, 183, 129)),
            ("Chłodnica", (159, 170, 168)),
        )
        for index, (name, color) in enumerate(components):
            row = pygame.Rect(panel.left + 14, panel.top + 82 + index * 66, 362, 54)
            pygame.draw.rect(self.screen, (38, 51, 57), row, border_radius=9)
            icon = pygame.Rect(row.left + 10, row.top + 11, 32, 32)
            pygame.draw.rect(self.screen, color, icon, border_radius=6)
            pygame.draw.rect(self.screen, (215, 225, 219), icon, 1, border_radius=6)

            if index == 1:
                for y in range(icon.top + 7, icon.bottom - 3, 5):
                    pygame.draw.line(
                        self.screen, (184, 202, 202),
                        (icon.left + 5, y), (icon.right - 5, y), 1
                    )
            elif index == 2:
                for fuse_index, fuse_color in enumerate(
                    ((231, 82, 70), (231, 183, 63), (71, 154, 198))
                ):
                    pygame.draw.rect(
                        self.screen, fuse_color,
                        (icon.left + 5 + fuse_index * 7, icon.top + 9, 5, 14),
                        border_radius=2,
                    )
            elif index == 6:
                for x in range(icon.left + 6, icon.right - 3, 5):
                    pygame.draw.line(
                        self.screen, (75, 91, 94),
                        (x, icon.top + 4), (x, icon.bottom - 4), 1
                    )

            label = self.small_font.render(name, True, (225, 232, 228))
            self.screen.blit(label, (icon.right + 12, row.centery - label.get_height() // 2))

    def _draw_engine_repair(self):
        shade = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        shade.fill((5, 9, 12, 195))
        self.screen.blit(shade, (0, 0))

        panel = pygame.Rect(135, 82, 830, 560)
        pygame.draw.rect(self.screen, (24, 35, 40), panel, border_radius=20)
        pygame.draw.rect(self.screen, (117, 153, 154), panel, 2, border_radius=20)
        problem = REPAIR_ORDERS[self.engine_view_order][3].lower()
        title_text = (
            "NAPRAWA UKŁADU HAMULCOWEGO"
            if "hamulce" in problem
            else "DEMONTAŻ I NAPRAWA SILNIKA"
        )
        title = self.font.render(title_text, True, WHITE)
        self.screen.blit(title, (panel.left + 23, panel.top + 17))

        parts = self.engine_parts_by_order[self.engine_view_order]
        completed_count = sum(part["action"] is not None for part in parts)
        summary = self.small_font.render(
            "Wykonane części: {}/{}".format(completed_count, len(parts)),
            True,
            (177, 203, 198),
        )
        self.screen.blit(summary, (panel.left + 25, panel.top + 49))

        for index, part in enumerate(parts):
            row = self.engine_part_rows[index]
            selected = index == self.engine_selected_part
            row_fill = (60, 82, 85) if selected else (38, 51, 57)
            pygame.draw.rect(self.screen, row_fill, row, border_radius=9)
            if selected:
                pygame.draw.rect(self.screen, (119, 191, 176), row, 2, border_radius=9)

            name = self.small_font.render(part["name"], True, WHITE)
            self.screen.blit(name, (row.left + 12, row.top + 6))
            rust_color = (
                (101, 193, 128)
                if part["rust"] < 30
                else (225, 177, 77)
                if part["rust"] < 60
                else (222, 107, 87)
            )
            rust_bar = pygame.Rect(row.left + 12, row.bottom - 18, 176, 8)
            pygame.draw.rect(self.screen, (21, 28, 31), rust_bar, border_radius=4)
            pygame.draw.rect(
                self.screen,
                rust_color,
                (rust_bar.left, rust_bar.top, round(rust_bar.width * part["rust"] / 100), rust_bar.height),
                border_radius=4,
            )
            rust_label = self.small_font.render(
                "Rdza {}%".format(part["rust"]), True, (210, 218, 213)
            )
            self.screen.blit(rust_label, (rust_bar.right + 10, row.bottom - 23))

            if part["action"] is None:
                state = "ROZKRĘCONA" if part["disassembled"] else "ZAMONTOWANA"
            else:
                state = part["action"].upper()
            state_text = self.small_font.render(state, True, (183, 205, 194))
            self.screen.blit(
                state_text, state_text.get_rect(midright=(row.right - 10, row.top + 17))
            )

        detail_panel = pygame.Rect(518, 152, 428, 392)
        pygame.draw.rect(self.screen, (31, 47, 53), detail_panel, border_radius=14)
        pygame.draw.rect(
            self.screen, (89, 126, 131), detail_panel, 1, border_radius=14
        )

        selected_part = parts[self.engine_selected_part]
        detail_x = detail_panel.left + 20
        detail_title = self.font.render(selected_part["name"], True, WHITE)
        self.screen.blit(detail_title, (detail_x, 174))
        current_quality = (
            selected_part["quality"]
            if selected_part["quality"] is not None
            else 100 - selected_part["rust"]
        )
        condition = self.small_font.render(
            "Jakość części: {}%".format(current_quality), True, (216, 226, 218)
        )
        self.screen.blit(condition, (detail_x, 215))

        quality_bar = pygame.Rect(detail_x, 245, 380, 18)
        pygame.draw.rect(self.screen, (17, 25, 29), quality_bar, border_radius=8)
        pygame.draw.rect(
            self.screen,
            (99, 194, 129),
            (
                quality_bar.left,
                quality_bar.top,
                round(quality_bar.width * current_quality / 100),
                quality_bar.height,
            ),
            border_radius=8,
        )

        if selected_part["action"] is None and not selected_part["disassembled"]:
            action_text = "Najpierw odkręć część, aby ją naprawić."
            pygame.draw.rect(
                self.screen, (66, 104, 119), self.engine_disassemble_button,
                border_radius=8
            )
            button_text = self.small_font.render("ROZKRĘĆ  [SPACJA]", True, WHITE)
            self.screen.blit(
                button_text,
                button_text.get_rect(center=self.engine_disassemble_button.center),
            )
        elif selected_part["action"] is None:
            action_text = "Wybierz naprawę albo wymień część na nową."
            for button, label, color in (
                (self.engine_repair_button, "NAPRAW  [1]", (64, 125, 86)),
                (self.engine_replace_button, "WYMIANA  [2]", (131, 98, 56)),
            ):
                pygame.draw.rect(self.screen, color, button, border_radius=8)
                button_text = self.small_font.render(label, True, WHITE)
                self.screen.blit(button_text, button_text.get_rect(center=button.center))
        else:
            action_text = "Część zamontowana; jakość wynika z rdzy."

        action_hint = self.small_font.render(
            action_text, True, (190, 207, 199)
        )
        self.screen.blit(action_hint, (detail_x, 292))
        for line_index, line in enumerate(
            ("Naprawa usuwa 65% rdzy;", "wymiana daje nową część (100%).")
        ):
            rust_explanation = self.small_font.render(
                line, True, (163, 187, 184)
            )
            self.screen.blit(rust_explanation, (detail_x, 324 + line_index * 20))
        if self.engine_repair_status:
            status_color = (
                (143, 220, 159)
                if "naprawiono" in self.engine_repair_status.lower()
                or "wymieniono" in self.engine_repair_status.lower()
                or "wymagane części gotowe" in self.engine_repair_status.lower()
                else (221, 202, 145)
            )
            status = self.small_font.render(
                self.engine_repair_status, True, status_color
            )
            self.screen.blit(status, (detail_x, 366))

        footer = self.small_font.render(
            "Kliknij część, aby ją wybrać. D / ESC - zamknij",
            True,
            (168, 189, 187),
        )
        self.screen.blit(footer, (panel.left + 24, panel.bottom - 30))

    def _fluid_target_range(self):
        fluid = FLUID_SERVICES[self.fluid_index]
        if self.fluid_stage == "suction":
            return fluid[2], fluid[3]
        return fluid[4], fluid[5]

    def _reset_fluid_stage(self):
        self.fluid_level = 100.0 if self.fluid_stage == "suction" else 0.0
        self.fluid_failed = False
        self.fluid_action_held = False
        self.fluid_status = ""

    def _complete_fluid_stage(self):
        if self.fluid_stage == "suction":
            self.fluid_stage = "fill"
            self.fluid_level = 0.0
            self.fluid_status = "Stary płyn odessany. Dolej świeży."
            return

        if self.fluid_index + 1 == len(FLUID_SERVICES):
            self.fluid_complete = True
            self.fluid_status = "Wymiana obu płynów zakończona!"
            return

        self.fluid_index += 1
        self.fluid_stage = "suction"
        self.fluid_level = 100.0
        self.fluid_status = "Gotowe. Czas na kolejny płyn."

    def _update_fluid_minigame(self, dt, action_held):
        if not self.fluid_minigame_open or self.fluid_complete:
            self.fluid_action_held = False
            return
        if self.fluid_failed:
            self.fluid_action_held = False
            return

        lower_limit, upper_limit = self._fluid_target_range()
        if action_held:
            change = 28 * dt
            if self.fluid_stage == "suction":
                self.fluid_level = max(0.0, self.fluid_level - change)
                if self.fluid_level < lower_limit:
                    self.fluid_failed = True
                    self.fluid_status = "Za dużo odessano. Naciśnij R, aby ponowić."
            else:
                self.fluid_level = min(100.0, self.fluid_level + change)
                if self.fluid_level > upper_limit:
                    self.fluid_failed = True
                    self.fluid_status = "Za dużo dolano. Naciśnij R, aby ponowić."
            self.fluid_action_held = True
        elif self.fluid_action_held:
            self.fluid_action_held = False
            if lower_limit <= self.fluid_level <= upper_limit:
                self._complete_fluid_stage()
            else:
                self.fluid_failed = True
                self.fluid_status = "Poza zielonym polem. Naciśnij R, aby ponowić."

    def _draw_fluid_minigame(self):
        shade = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        shade.fill((5, 9, 12, 190))
        self.screen.blit(shade, (0, 0))

        panel = pygame.Rect(155, 106, 790, 510)
        pygame.draw.rect(self.screen, (25, 36, 41), panel, border_radius=20)
        pygame.draw.rect(self.screen, (112, 151, 154), panel, 2, border_radius=20)

        title = self.font.render("SERWIS PŁYNÓW", True, WHITE)
        self.screen.blit(title, (panel.left + 28, panel.top + 20))
        if self.fluid_complete:
            stage_label = "GOTOWE"
        else:
            stage_label = "ODSYSANIE" if self.fluid_stage == "suction" else "DOLEWANIE"
        fluid_name, fluid_color, *_ = FLUID_SERVICES[self.fluid_index]
        subtitle = self.small_font.render(
            "{}  |  {}  |  płyn {}/{}".format(
                fluid_name, stage_label, self.fluid_index + 1, len(FLUID_SERVICES)
            ),
            True,
            (180, 203, 199),
        )
        self.screen.blit(subtitle, (panel.left + 30, panel.top + 53))
        pygame.draw.line(
            self.screen, (75, 99, 103),
            (panel.left + 24, panel.top + 82), (panel.right - 24, panel.top + 82), 1
        )

        tank = pygame.Rect(panel.left + 56, panel.top + 119, 112, 278)
        pygame.draw.rect(self.screen, (45, 59, 64), tank, border_radius=12)
        pygame.draw.rect(self.screen, (190, 207, 204), tank, 3, border_radius=12)
        inside = tank.inflate(-14, -14)
        pygame.draw.rect(self.screen, (17, 26, 30), inside, border_radius=7)

        lower_limit, upper_limit = self._fluid_target_range()
        target_top = inside.bottom - round(inside.height * upper_limit / 100)
        target_bottom = inside.bottom - round(inside.height * lower_limit / 100)
        target = pygame.Rect(inside.left, target_top, inside.width, target_bottom - target_top)
        fill_height = round(inside.height * self.fluid_level / 100)
        liquid = pygame.Rect(
            inside.left, inside.bottom - fill_height, inside.width, fill_height
        )
        pygame.draw.rect(self.screen, fluid_color, liquid, border_radius=6)
        pygame.draw.rect(self.screen, (69, 132, 86), target)
        pygame.draw.line(
            self.screen, (178, 229, 174),
            (target.left - 5, target.top), (target.right + 5, target.top), 2
        )
        pygame.draw.rect(self.screen, (220, 232, 222), inside, 1, border_radius=7)

        for percent in (0, 25, 50, 75, 100):
            y = inside.bottom - round(inside.height * percent / 100)
            pygame.draw.line(
                self.screen, (166, 183, 180),
                (tank.right + 3, y), (tank.right + 11, y), 1
            )
            tick = self.small_font.render(str(percent), True, (180, 195, 190))
            self.screen.blit(tick, (tank.right + 16, y - tick.get_height() // 2))

        right_x = panel.left + 245
        if self.fluid_complete:
            explanation = "Wszystkie płyny zostały wymienione."
            target_text = "Komora silnika jest gotowa."
        elif self.fluid_stage == "suction":
            explanation = "Przytrzymaj, aby odessać zużyty płyn."
            target_text = "Zwolnij w zielonym polu: {}-{}%".format(
                lower_limit, upper_limit
            )
        else:
            explanation = "Przytrzymaj, aby dolać świeży płyn."
            target_text = "Zwolnij w zielonym polu: {}-{}%".format(
                lower_limit, upper_limit
            )

        instruction = self.small_font.render(explanation, True, (224, 232, 226))
        self.screen.blit(instruction, (right_x, panel.top + 138))
        target_label = self.small_font.render(target_text, True, (160, 219, 167))
        self.screen.blit(target_label, (right_x, panel.top + 168))

        value = self.font.render("{:0.0f}%".format(self.fluid_level), True, WHITE)
        self.screen.blit(value, (right_x, panel.top + 215))
        if self.fluid_complete:
            status_color = (151, 224, 163)
        elif self.fluid_failed:
            status_color = (244, 148, 129)
        else:
            status_color = (188, 203, 199)
        status_text = self.fluid_status or "Uważaj na zielony zakres."
        status = self.small_font.render(status_text, True, status_color)
        self.screen.blit(status, (right_x, panel.top + 256))

        action = self.small_font.render(
            "SPACJA lub przytrzymaj LPM", True, (232, 207, 145)
        )
        self.screen.blit(action, (right_x, panel.top + 317))
        controls = "F / ESC - zamknij"
        if self.fluid_failed:
            controls = "R - ponów etap   |   " + controls
        footer = self.small_font.render(controls, True, (174, 193, 191))
        self.screen.blit(footer, (panel.left + 28, panel.bottom - 34))

    def _draw_engine_camera(self):
        self._update_camera()
        normal_camera_x = self.camera_x
        normal_camera_y = self.camera_y
        lift_index = self.order_assignments[self.engine_view_order]
        lift = self.lifts[lift_index]
        target_camera_x = max(
            0, min(lift.centerx - SCREEN_WIDTH / 2, WORLD_WIDTH - SCREEN_WIDTH)
        )
        target_camera_y = max(
            0, min(lift.centery - SCREEN_HEIGHT / 2, WORLD_HEIGHT - SCREEN_HEIGHT)
        )
        self.camera_x = normal_camera_x + (
            target_camera_x - normal_camera_x
        ) * self.engine_zoom
        self.camera_y = normal_camera_y + (
            target_camera_y - normal_camera_y
        ) * self.engine_zoom

        display_surface = self.screen
        self.screen = self.scene_surface
        self._draw_garage_scene()
        self.screen = display_surface

        zoom_scale = 1 + self.engine_zoom * 1.5
        zoomed_size = (
            round(SCREEN_WIDTH * zoom_scale),
            round(SCREEN_HEIGHT * zoom_scale),
        )
        zoomed_scene = pygame.transform.smoothscale(self.scene_surface, zoomed_size)
        self.screen.fill((12, 17, 19))
        self.screen.blit(
            zoomed_scene,
            (
                (SCREEN_WIDTH - zoomed_size[0]) // 2,
                (SCREEN_HEIGHT - zoomed_size[1]) // 2,
            ),
        )

        panel = pygame.Surface((SCREEN_WIDTH, 68), pygame.SRCALPHA)
        panel.fill((18, 25, 29, 225))
        self.screen.blit(panel, (0, 0))
        _, model, _, _, _, _ = REPAIR_ORDERS[self.engine_view_order]
        title = self.font.render("MASKA OTWARTA  /  {}".format(model), True, WHITE)
        instruction = self.small_font.render(
            "F - płyny  |  D - napraw silnik  |  E - zamknij maskę",
            True,
            (190, 211, 207),
        )
        self.screen.blit(title, (22, 7))
        self.screen.blit(instruction, (24, 40))
        self._draw_engine_parts_panel()
        if self.fluid_minigame_open:
            self._draw_fluid_minigame()
        elif self.engine_repair_open:
            self._draw_engine_repair()
        pygame.display.flip()

    def run(self):
        while self.running:
            dt = min(self.clock.tick(60) / 1000, 0.05)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.KEYDOWN:
                    if self.engine_view_order is not None:
                        if self.fluid_minigame_open:
                            if event.key in (pygame.K_f, pygame.K_ESCAPE):
                                self.fluid_minigame_open = False
                                self.fluid_action_held = False
                            elif event.key == pygame.K_r and self.fluid_failed:
                                self._reset_fluid_stage()
                        elif self.engine_repair_open:
                            if event.key in (pygame.K_d, pygame.K_ESCAPE):
                                self.engine_repair_open = False
                            elif event.key == pygame.K_SPACE:
                                self._disassemble_engine_part()
                            elif event.key == pygame.K_1:
                                self._finish_engine_part(replace_part=False)
                            elif event.key == pygame.K_2:
                                self._finish_engine_part(replace_part=True)
                        elif event.key == pygame.K_f:
                            self.fluid_minigame_open = True
                        elif event.key == pygame.K_d:
                            self.engine_repair_open = True
                            self.engine_selected_part = 0
                            self.engine_repair_status = ""
                        elif event.key in (pygame.K_e, pygame.K_ESCAPE):
                            self.hood_open = False
                    elif event.key == pygame.K_e and not (self.tablet_open or self.phone_open):
                        order_index = self._nearest_repair_order()
                        if order_index is not None:
                            self.engine_view_order = order_index
                            self.hood_open = True
                    elif event.key == pygame.K_TAB:
                        self.tablet_open = not self.tablet_open
                        self.phone_open = False
                    elif event.key == pygame.K_p:
                        self.phone_open = not self.phone_open
                        self.tablet_open = False
                    elif event.key == pygame.K_ESCAPE:
                        if self.tablet_open or self.phone_open:
                            self.tablet_open = False
                            self.phone_open = False
                        else:
                            self.running = False
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if self.engine_view_order is not None:
                        if self.engine_repair_open:
                            self._handle_engine_repair_click(event.pos)
                    else:
                        if self.phone_button.collidepoint(event.pos):
                            self.phone_open = not self.phone_open
                            self.tablet_open = False
                        elif self.tablet_button.collidepoint(event.pos):
                            self.tablet_open = not self.tablet_open
                            self.phone_open = False
                        elif self.phone_open and self.phone_close_button.collidepoint(event.pos):
                            self.phone_open = False
                        elif self.phone_open:
                            for order_index, button in enumerate(self.order_buttons):
                                if button.collidepoint(event.pos):
                                    self._handle_phone_order_click(order_index)
                                    break
                        elif self.tablet_open and self.tablet_close_button.collidepoint(event.pos):
                            self.tablet_open = False

            if self.fluid_minigame_open:
                keys = pygame.key.get_pressed()
                mouse_buttons = pygame.mouse.get_pressed()
                self._update_fluid_minigame(
                    dt, keys[pygame.K_SPACE] or mouse_buttons[0]
                )

            if self.engine_view_order is not None:
                if self.hood_open:
                    self.engine_zoom = min(1.0, self.engine_zoom + dt * 2.4)
                else:
                    self.engine_zoom = max(0.0, self.engine_zoom - dt * 2.4)
                    if self.engine_zoom == 0:
                        self.engine_view_order = None

            if not (
                self.tablet_open
                or self.phone_open
                or self.engine_view_order is not None
            ):
                keys = pygame.key.get_pressed()
                dx = float(keys[pygame.K_d] or keys[pygame.K_RIGHT]) - float(
                    keys[pygame.K_a] or keys[pygame.K_LEFT]
                )
                dy = float(keys[pygame.K_s] or keys[pygame.K_DOWN]) - float(
                    keys[pygame.K_w] or keys[pygame.K_UP]
                )
                if dx and dy:
                    length = math.sqrt(dx * dx + dy * dy)
                    dx /= length
                    dy /= length

                self._move_player(dx * PLAYER_SPEED * dt, dy * PLAYER_SPEED * dt)
            self._draw()

        pygame.quit()


if __name__ == "__main__":
    GarageGame().run()