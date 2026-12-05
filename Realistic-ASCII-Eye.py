import math
import numpy as np
import pygame

# إعدادات النافذة والشبكة
COLS, ROWS = 140, 74
CELL_W, CELL_H = 8, 12
WIDTH, HEIGHT = COLS * CELL_W, ROWS * CELL_H
TARGET_FPS = 120

# رموز ASCII متدرجة من الأخف إلى الأكثر كثافة
ASCII_CHARS = " .:-=+*#%@"
NUM_CHARS = len(ASCII_CHARS)

# إحداثيات الشبكة الموحدة مع الحفاظ على النسبة الهندسية للخلية
y_idx, x_idx = np.mgrid[0:ROWS, 0:COLS]
aspect = (ROWS * CELL_H) / (COLS * CELL_W)
nx = (x_idx / (COLS - 1)) * 2.0 - 1.0
ny = ((y_idx / (ROWS - 1)) * 2.0 - 1.0) * aspect


class Spring1D:
    """محاكاة فيزيائية بنظام النابض والتخميد لحركة ناعمة وطبيعية"""

    def __init__(self, value: float = 0.0, stiffness: float = 140.0, damping: float = 18.0):
        self.value = value
        self.vel = 0.0
        self.stiffness = stiffness
        self.damping = damping

    def update(self, target: float, dt: float) -> float:
        dt = min(dt, 0.033)
        force = (target - self.value) * self.stiffness - self.vel * self.damping
        self.vel += force * dt
        self.value += self.vel * dt
        return self.value


def quantize_color(rgb_arr: np.ndarray, step: int = 8) -> np.ndarray:
    """تقريب الألوان إلى خطوات لتسريع التجميع والـ FPS مع الحفاظ على التدرج الواقعي"""
    q = np.clip(((rgb_arr + step // 2) // step) * step, 0, 255).astype(np.uint8)
    return q


def render_realistic_eye(
    t: float,
    yaw: float,
    pitch: float,
    pupil_radius: float,
    lid_open: float,
):
    # إزاحة مركز القزحية والبؤبؤ حسب زاوية النظر
    iris_offset_x = yaw * 0.34
    iris_offset_y = pitch * 0.30

    # شكل فتحة الجفن العلوي والسفلي (لوزي واقعي مع استجابة خفيفة لاتجاه النظر)
    eye_half_w = 0.84
    w_norm = np.clip(nx / eye_half_w, -1.0, 1.0)
    arch = np.maximum(0.0, 1.0 - w_norm * w_norm) ** 0.62

    upper_amp = 0.44 * lid_open * (1.0 - pitch * 0.14)
    lower_amp = 0.36 * lid_open * (1.0 + pitch * 0.10)

    upper_y = -upper_amp * arch
    lower_y = lower_amp * arch
    inside_lid = (np.abs(nx) < eye_half_w) & (ny >= upper_y) & (ny <= lower_y)

    # إحداثيات كرة العين الكروية (3D sphere projection خفيفة)
    sphere_r2 = np.clip(1.0 - (nx * 0.78) ** 2 - (ny * 0.95) ** 2, 0.05, 1.0)
    sphere_nz = np.sqrt(sphere_r2)

    # إحداثيات القزحية والبؤبؤ بالنسبة لمركز العين المتحرك
    ex = nx - iris_offset_x
    ey = ny - iris_offset_y

    # تسطيح خفيف للزاوية عند النظر الجانبي لإعطاء عمق كروي للقرنية/القزحية
    ex_proj = ex / max(0.55, 1.0 - abs(yaw) * 0.25)
    ey_proj = ey / max(0.65, 1.0 - abs(pitch) * 0.20)

    r = np.sqrt(ex_proj * ex_proj + ey_proj * ey_proj)
    theta = np.arctan2(ey_proj, ex_proj)

    # إضاءة اتجاهية ناعمة من الأعلى واليسار
    light_x, light_y = -0.35, -0.40
    ndotl = np.clip(
        sphere_nz * 0.75 + (-nx * light_x - ny * light_y) * 0.35, 0.15, 1.0
    )

    # ظلال حواف الجفون والزوايا الداخلية/الخارجية للعين (Ambient Occlusion)
    dist_upper = np.maximum(0.0, ny - upper_y)
    dist_lower = np.maximum(0.0, lower_y - ny)
    lid_shadow = 1.0 - 0.42 * np.exp(-dist_upper / 0.065) - 0.35 * np.exp(-dist_lower / 0.065)
    corner_shadow = 1.0 - 0.28 * (np.abs(nx) / eye_half_w) ** 2.2
    ao = np.clip(lid_shadow * corner_shadow, 0.35, 1.0)

    # --- 1. الصلبة / بياض العين الواقعي (Sclera) ---
    # لون عاجي دافئ وليس أبيض ناصعاً مصطنعاً
    vein_wave = np.abs(np.sin(theta * 17.0 + r * 7.5 + 0.6 * np.sin(r * 14.0))) ** 28.0
    vein_mask = (r > 0.44) & (r < 1.05) & (np.abs(nx) > 0.22)
    veins = np.where(vein_mask, vein_wave * ao * (0.45 + 0.55 * np.abs(nx)), 0.0)

    sclera_base = 218.0 * ndotl * ao
    sclera_r = np.clip(sclera_base + veins * 38.0, 45, 232)
    sclera_g = np.clip(sclera_base * 0.94 - veins * 95.0, 30, 218)
    sclera_b = np.clip(sclera_base * 0.87 - veins * 90.0, 28, 202)

    sclera_intensity = np.clip(0.32 + 0.48 * ndotl * ao + veins * 0.18, 0.1, 0.92)

    # --- 2. القزحية الواقعية (Iris - عسلي/كهرماني دافئ بعمق حقيقي) ---
    iris_outer = 0.45
    in_iris = r <= iris_outer
    r_norm = np.clip((r - pupil_radius) / max(0.05, iris_outer - pupil_radius), 0.0, 1.0)

    # ألياف القزحية الشعاعية وطوق القزحية (Collarette) وحلقة الحوف الداكنة (Limbal Ring)
    fibers = (
        0.55
        + 0.25 * np.sin(theta * 54.0 + np.sin(theta * 11.0) * 1.4 + r * 14.0)
        + 0.20 * np.cos(theta * 92.0 - r * 24.0)
    )
    fibers = np.clip(fibers, 0.0, 1.0)

    collarette = np.exp(-(((r_norm - 0.36) / 0.11) ** 2)) * 0.28
    limbal_ring = np.exp(-(((1.0 - r_norm) / 0.13) ** 2))
    depth_shade = (1.0 - 0.35 * r_norm) * (1.0 - 0.55 * limbal_ring)

    iris_tone = np.clip((0.35 + 0.55 * fibers + collarette) * depth_shade * ao, 0.08, 1.0)

    iris_r = np.clip(72.0 + iris_tone * 142.0, 35, 225)
    iris_g = np.clip(42.0 + iris_tone * 92.0 + collarette * 25.0, 20, 150)
    iris_b = np.clip(18.0 + iris_tone * 36.0, 10, 72)

    iris_intensity = np.clip(0.28 + iris_tone * 0.66, 0.15, 0.96)

    # --- 3. البؤبؤ (Pupil) ---
    in_pupil = r <= pupil_radius
    pupil_r = np.full_like(sclera_r, 8.0)
    pupil_g = np.full_like(sclera_g, 7.0)
    pupil_b = np.full_like(sclera_b, 9.0)
    pupil_intensity = np.full_like(sclera_intensity, 0.18)

    # --- 4. انعكاسات القرنية الرطبة (Specular Highlights) ---
    # لمعة رئيسية كبيرة ولمعة ثانوية صغيرة لتعطي إحساس الرطوبة والواقعية
    hl1_dx = (ex_proj + 0.13) / 0.062
    hl1_dy = (ey_proj + 0.14) / 0.052
    hl1 = np.exp(-(hl1_dx * hl1_dx + hl1_dy * hl1_dy) * 1.6) > 0.32

    hl2_dx = (ex_proj - 0.11) / 0.032
    hl2_dy = (ey_proj - 0.09) / 0.028
    hl2 = np.exp(-(hl2_dx * hl2_dx + hl2_dy * hl2_dy) * 1.8) > 0.42

    highlight = hl1 | hl2

    # دمج الطبقات بالترتيب الواقعي
    out_r = np.where(in_iris, iris_r, sclera_r)
    out_g = np.where(in_iris, iris_g, sclera_g)
    out_b = np.where(in_iris, iris_b, sclera_b)
    out_int = np.where(in_iris, iris_intensity, sclera_intensity)

    out_r = np.where(in_pupil, pupil_r, out_r)
    out_g = np.where(in_pupil, pupil_g, out_g)
    out_b = np.where(in_pupil, pupil_b, out_b)
    out_int = np.where(in_pupil, pupil_intensity, out_int)

    # اللمعة تظهر فوق القزحية والبؤبؤ والصلبة ضمن فتحة العين
    out_r = np.where(highlight, 248.0, out_r)
    out_g = np.where(highlight, 246.0, out_g)
    out_b = np.where(highlight, 244.0, out_b)
    out_int = np.where(highlight, 1.0, out_int)

    # تطبيق قناع الجفن (خارج الجفن يكون أسود/داكن جداً)
    final_r = np.where(inside_lid, out_r, 6.0)
    final_g = np.where(inside_lid, out_g, 6.0)
    final_b = np.where(inside_lid, out_b, 7.0)
    final_int = np.where(inside_lid, out_int, 0.0)

    rgb = quantize_color(np.stack([final_r, final_g, final_b], axis=-1), step=8)
    char_idx = np.where(
        inside_lid,
        np.clip((final_int * (NUM_CHARS - 1)).astype(np.int32), 1, NUM_CHARS - 1),
        0,
    )
    return char_idx, rgb


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.DOUBLEBUF)
    pygame.display.set_caption("Realistic Physics ASCII Eye")
    clock = pygame.time.Clock()

    font = pygame.font.SysFont("Consolas,DejaVu Sans Mono,Courier New,monospace", CELL_H, bold=True)
    hud_font = pygame.font.SysFont("Consolas,monospace", 14, bold=True)

    # تخزين مسبق للرموز البيضاء الأساسية
    base_glyphs = [font.render(ch, True, (255, 255, 255)) for ch in ASCII_CHARS]
    colored_cache: dict[tuple[int, int, int, int], pygame.Surface] = {}

    def get_glyph(char_i: int, col_tuple: tuple[int, int, int]) -> pygame.Surface:
        key = (char_i, col_tuple[0], col_tuple[1], col_tuple[2])
        surf = colored_cache.get(key)
        if surf is None:
            surf = base_glyphs[char_i].copy()
            surf.fill(col_tuple, special_flags=pygame.BLEND_RGB_MULT)
            # إبقاء الكاش محدوداً للحفاظ على سرعة الذاكرة والـ FPS
            if len(colored_cache) > 2500:
                colored_cache.clear()
            colored_cache[key] = surf
        return surf

    # متغيرات الفيزياء
    yaw_spring = Spring1D(0.0, stiffness=150.0, damping=19.0)
    pitch_spring = Spring1D(0.0, stiffness=150.0, damping=19.0)
    pupil_spring = Spring1D(0.16, stiffness=65.0, damping=13.0)

    running = True
    start_ticks = pygame.time.get_ticks()

    # وضع الماوس في الوسط كبداية
    mx, my = WIDTH // 2, HEIGHT // 2

    while running:
        dt = clock.tick(TARGET_FPS) / 1000.0
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False
            elif event.type == pygame.MOUSEMOTION:
                mx, my = event.pos

        t = (pygame.time.get_ticks() - start_ticks) / 1000.0

        # تحويل إحداثيات الماوس إلى فضاء العين الموحد
        mouse_nx = (mx / max(1, WIDTH - 1)) * 2.0 - 1.0
        mouse_ny = ((my / max(1, HEIGHT - 1)) * 2.0 - 1.0) * aspect

        # حساب زاوية النظر المستهدفة
        target_yaw = float(np.clip(mouse_nx * 0.65, -0.75, 0.75))
        target_pitch = float(np.clip(mouse_ny * 0.65, -0.75, 0.75))

        yaw = yaw_spring.update(target_yaw, dt)
        pitch = pitch_spring.update(target_pitch, dt)

        # موقع البؤبؤ الحالي في الفضاء الموحد
        pupil_x = yaw * 0.34
        pupil_y = pitch * 0.30

        # المسافة بين مؤشر الماوس والبؤبؤ:
        # قريب من البؤبؤ -> يتوسع (قيمة أكبر)
        # بعيد عن البؤبؤ -> ينكمش (قيمة أصغر)
        dist_to_pupil = math.hypot(mouse_nx - pupil_x, mouse_ny - pupil_y)
        proximity = math.exp(-((dist_to_pupil / 0.55) ** 2))  # 1.0 عند البؤبؤ، يقترب من 0 عند الابتعاد

        min_pupil = 0.085  # أقصى انكماش عند الابتعاد
        max_pupil = 0.255  # أقصى توسع عند الاقتراب
        target_pupil = min_pupil + (max_pupil - min_pupil) * proximity
        pupil_radius = pupil_spring.update(target_pupil, dt)

        # حركة رمش طبيعية
        blink_cycle = t % 4.5
        if blink_cycle < 0.15:
            lid_open = abs((blink_cycle / 0.15) * 2.0 - 1.0)
        else:
            lid_open = 1.0

        char_idx, rgb = render_realistic_eye(t, yaw, pitch, pupil_radius, lid_open)

        screen.fill((6, 6, 7))

        # رسم الخلايا النشطة فقط
        active_rows, active_cols = np.where(char_idx > 0)
        for r, c in zip(active_rows.tolist(), active_cols.tolist()):
            ci = int(char_idx[r, c])
            col = (int(rgb[r, c, 0]), int(rgb[r, c, 1]), int(rgb[r, c, 2]))
            screen.blit(get_glyph(ci, col), (c * CELL_W, r * CELL_H))

        fps_val = clock.get_fps()
        hud_text = hud_font.render(f"FPS: {fps_val:5.1f} | Pupil dist: {dist_to_pupil:.2f}", True, (190, 185, 175))
        screen.blit(hud_text, (10, 8))

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
