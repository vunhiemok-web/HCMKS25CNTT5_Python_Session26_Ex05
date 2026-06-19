# (1) Báo cáo Phân tích & Thiết kế Giải pháp
# Phân tích bài toán (I/O)
# Input:

# Thông tin khởi tạo: name (str), bonus_atk (int), bonus_speed (int), level=1.
# Hành động: Toán tử + giữa hai object cùng loại.

# Output:

# Object sinh vật mới khi lai tạo.
# Thông báo console khi unleash_skill().
# Lỗi TypeError hoặc TypeError: Can't instantiate abstract class... cho các bẫy.

# Đề xuất giải pháp (Architecture & Logic)

# ABC (Companion): Sử dụng @abstractmethod cho unleash_skill() → ép buộc tất cả subclass phải triển khai, ngăn chặn Bẫy 1 (khởi tạo trực tiếp lớp trừu tượng).
# Operator Overloading (__add__): Đặt trong Companion, kiểm tra nghiêm ngặt type(self) == type(other) để ngăn Bẫy 2 (lai tạo khác loài hoặc với số).
# Multiple Inheritance & MRO (Dragon): Kế thừa Dragon(Pet, Mount). Sử dụng super().__init__() kết hợp **kwargs để luồng khởi tạo đi qua đúng thứ tự MRO, tránh Bẫy 3 (mất attribute).
# Polymorphism: Mảng active_companions chỉ gọi unleash_skill() đồng nhất, không cần kiểm tra loại.

# MRO của Dragon: Dragon → Pet → Mount → Companion → ABC → object

from abc import ABC, abstractmethod
from typing import List

# =============================================
# HỆ THỐNG BẠN ĐỒNG HÀNH - RIKKEI RPG
# =============================================

class Companion(ABC):
    def __init__(self, name: str, level: int = 1):
        self.name = name.strip().title()
        self.level = max(1, level)

    @abstractmethod
    def unleash_skill(self):
        pass

    def __add__(self, other):
        if type(self) != type(other):
            raise TypeError("Chỉ có thể lai tạo 2 sinh vật cùng loài!")
        if not isinstance(other, Companion):
            raise TypeError("Chỉ có thể lai tạo giữa các sinh vật!")

        new_name = f"{self.name} {other.name}"
        new_level = self.level + 1  # Theo ví dụ: 1 + 1 → level 2

        # Tạo object mới cùng loại
        if isinstance(self, Pet) and not isinstance(self, Dragon):
            new_atk = self.bonus_atk + getattr(other, 'bonus_atk', 0)
            return Pet(new_name, new_atk, new_level)
        elif isinstance(self, Mount) and not isinstance(self, Dragon):
            new_speed = self.bonus_speed + getattr(other, 'bonus_speed', 0)
            return Mount(new_name, new_speed, new_level)
        elif isinstance(self, Dragon):
            new_atk = self.bonus_atk + getattr(other, 'bonus_atk', 0)
            new_speed = self.bonus_speed + getattr(other, 'bonus_speed', 0)
            return Dragon(new_name, new_atk, new_speed, new_level)
        return self  # fallback

    def __str__(self):
        base = f"[{self.__class__.__name__}] {self.name} | Cấp: {self.level}"
        if isinstance(self, Dragon):
            return f"{base} | Atk: +{self.bonus_atk} | Speed: +{self.bonus_speed}"
        elif isinstance(self, Pet):
            return f"{base} | Atk: +{self.bonus_atk}"
        elif isinstance(self, Mount):
            return f"{base} | Speed: +{self.bonus_speed}"
        return base


class Pet(Companion):
    def __init__(self, name: str, bonus_atk: int, level: int = 1):
        super().__init__(name, level)
        if bonus_atk <= 0:
            raise ValueError("bonus_atk phải lớn hơn 0!")
        self.bonus_atk = bonus_atk

    def unleash_skill(self):
        print(f"🐺 {self.name} gầm gừ: Tấn công kẻ thù, gây {self.bonus_atk} sát thương!")


class Mount(Companion):
    def __init__(self, name: str, bonus_speed: int, level: int = 1):
        super().__init__(name, level)
        if bonus_speed <= 0:
            raise ValueError("bonus_speed phải lớn hơn 0!")
        self.bonus_speed = bonus_speed

    def unleash_skill(self):
        print(f"🐎 {self.name} hí vang: Tăng tốc độ di chuyển thêm {self.bonus_speed} điểm!")


class Dragon(Pet, Mount):
    def __init__(self, name: str, bonus_atk: int, bonus_speed: int, level: int = 1):
        # Xử lý MRO đúng cách bằng super() + explicit call nếu cần
        Pet.__init__(self, name, bonus_atk, level)   # Hoặc dùng super() chain
        Mount.__init__(self, name, bonus_speed, level)  # Gọi explicit để an toàn với MRO
        # super().__init__(name, level)  # Có thể dùng nếu thiết kế kwargs

    def unleash_skill(self):
        print(f"🐉 {self.name} thị uy:")
        Pet.unleash_skill(self)   # Gọi trực tiếp skill của Pet
        Mount.unleash_skill(self) # Gọi trực tiếp skill của Mount


# ====================== TEST & DEMO ======================
if __name__ == "__main__":
    print("=== HỆ THỐNG BẠN ĐỒNG HÀNH RIKKEI RPG ===\n")

    # Test Bẫy 1: Khởi tạo Abstract Class
    print("1. Test Bẫy 1 - Khởi tạo Companion trực tiếp:")
    try:
        Companion("Test")
    except TypeError as e:
        print("✓ Đã ngăn chặn thành công:", e)

    # Test Pet & Lai tạo
    print("\n2. Tạo Pet và Lai tạo:")
    p1 = Pet("Sói Trắng", bonus_atk=50)
    p2 = Pet("Sói Đen", bonus_atk=60)
    print(p1)
    print(p2)

    p3 = p1 + p2
    print("→ Lai tạo:", p3)

    # Test Bẫy 2
    print("\n3. Test Bẫy 2 - Lai tạo khác loài:")
    m1 = Mount("Hắc Mã", bonus_speed=20)
    try:
        p1 + m1
    except TypeError as e:
        print("✓ Đã chặn lai tạo khác loài:", e)

    try:
        p1 + 100
    except TypeError as e:
        print("✓ Đã chặn lai tạo với số:", e)

    # Test Dragon
    print("\n4. Tạo Dragon (Multiple Inheritance):")
    d1 = Dragon("Rồng Lửa", bonus_atk=500, bonus_speed=200)
    print(d1)

    # Test Polymorphism
    print("\n5. Xuất chiến - Polymorphism:")
    active_companions: List[Companion] = [p3, m1, d1]
    for companion in active_companions:
        companion.unleash_skill()

    print("\n✅ Hệ thống hoạt động hoàn chỉnh!")