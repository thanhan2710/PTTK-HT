"""Tạo biểu trưng Học viện Kỹ thuật Mật mã (kma_logo.png) sắc nét cho trang bìa báo cáo."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon, Rectangle, FancyBboxPatch

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "images", "kma_logo.png")
os.makedirs(os.path.dirname(OUT), exist_ok=True)

fig, ax = plt.subplots(figsize=(3.2, 3.4), dpi=250)
ax.set_xlim(-1.2, 1.2)
ax.set_ylim(-1.3, 1.25)
ax.set_aspect("equal")
ax.axis("off")

# Viền vòng nguyệt quế vàng ngoài
outer = Circle((0, 0.05), 1.04, facecolor="#FFFDF5", edgecolor="#D4AF37", linewidth=5)
ax.add_patch(outer)
inner_ring = Circle((0, 0.05), 0.94, facecolor="none", edgecolor="#B71C1C", linewidth=2, linestyle="--")
ax.add_patch(inner_ring)

# Khiên đỏ trung tâm
shield_pts = [
    (-0.68, 0.72), (0.68, 0.72),
    (0.68, -0.05), (0.45, -0.52),
    (0.0, -0.82), (-0.45, -0.52),
    (-0.68, -0.05),
]
shield = Polygon(shield_pts, closed=True, facecolor="#C62828", edgecolor="#D4AF37", linewidth=3.5)
ax.add_patch(shield)

# Ngôi sao vàng trên cùng
ax.text(0, 0.56, "★", fontsize=22, color="#FFD54F", ha="center", va="center", fontweight="bold")

# Chữ trên khiên
ax.text(0, 0.36, "HỌC VIỆN", fontsize=8.5, color="#FFD54F", ha="center", va="center", fontweight="bold", family="DejaVu Serif")
ax.text(0, 0.22, "KỸ THUẬT MẬT MÃ", fontsize=9.5, color="#FFFFFF", ha="center", va="center", fontweight="bold", family="DejaVu Serif")

# Quyển sách mở + Chìa khóa trắng
book_l = FancyBboxPatch((-0.36, -0.34), 0.34, 0.38, boxstyle="round,pad=0.02", facecolor="#FFFFFF", edgecolor="#D4AF37", linewidth=1.8)
book_r = FancyBboxPatch((0.02, -0.34), 0.34, 0.38, boxstyle="round,pad=0.02", facecolor="#FFFFFF", edgecolor="#D4AF37", linewidth=1.8)
ax.add_patch(book_l)
ax.add_patch(book_r)
# Chìa khóa vàng ở giữa
key_head = Circle((0, -0.04), 0.11, facecolor="#C62828", edgecolor="#D4AF37", linewidth=2.5)
ax.add_patch(key_head)
ax.plot([0, 0], [-0.15, -0.44], color="#D4AF37", linewidth=3.5)
ax.plot([0, 0.09], [-0.34, -0.34], color="#D4AF37", linewidth=2.5)
ax.plot([0, 0.07], [-0.41, -0.41], color="#D4AF37", linewidth=2.5)

# Năm thành lập
ax.text(0, -0.58, "1976", fontsize=11, color="#FFD54F", ha="center", va="center", fontweight="bold", family="DejaVu Serif")

# Dải ruy-băng đỏ bên dưới
ribbon = FancyBboxPatch((-0.92, -1.12), 1.84, 0.24, boxstyle="round,pad=0.03", facecolor="#B71C1C", edgecolor="#D4AF37", linewidth=2)
ax.add_patch(ribbon)
ax.text(0, -1.00, "ACADEMY OF CRYPTOGRAPHY TECHNIQUES", fontsize=6.6, color="#FFFFFF", ha="center", va="center", fontweight="bold")

plt.tight_layout(pad=0.05)
plt.savefig(OUT, dpi=250, transparent=False, facecolor="#FFFFFF")
plt.close()
print("Saved", OUT, os.path.getsize(OUT))
