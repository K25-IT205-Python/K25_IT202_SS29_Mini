import logging
from abc import ABC, abstractmethod

# Cấu hình logging
logging.basicConfig(
    filename="iot_system.log",
    filemode="a",
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger("RikkeiFactory")

# Danh mục mã lỗi
ERRORS = {
    "ERR-IOT-01": "Mã thiết bị không hợp lệ! Phải gồm đúng 10 ký tự và bắt đầu bằng tiền tố quy định.",
    "ERR-IOT-02": "Thao tác bị từ chối! Hệ thống chưa có thông tin thiết bị hoạt động.",
    "ERR-IOT-03": "Định dạng dữ liệu sai! Giá trị nhập vào phải là số lớn hơn 0.",
    "ERR-IOT-04": "Lỗi kiểu dữ liệu! Không thể thực hiện toán tử với đối tượng ngoài hệ thống.",
    "ERR-IOT-05": "Xung đột kiến trúc! Không thể xuất dữ liệu do cấu hình cổng ngoại vi không tương thích.",
    "ERR-IOT-06": "Lựa chọn không hợp lệ! Vui lòng nhập đúng số thứ tự chức năng từ 1 đến 7."
}

class BaseDevice(ABC):
    factory_name = "Rikkei Smart Factory"
    base_maintenance_cost = 1000000

    def __init__(self, device_id, name):
        self._device_id = device_id
        self._name = name.strip().upper()
        self.__operating_hours = 0

    @property
    def operating_hours(self):
        return self.__operating_hours

    @operating_hours.setter
    def operating_hours(self, value):
        if value < 0: raise ValueError
        self.__operating_hours = value

    @abstractmethod
    def track_performance(self): pass

    @abstractmethod
    def run_diagnostic(self): pass

    def __add__(self, other):
        if not isinstance(other, BaseDevice): raise TypeError
        return self.operating_hours + other.operating_hours

    def __lt__(self, other):
        if not isinstance(other, BaseDevice): raise TypeError
        return self.operating_hours < other.operating_hours

    @staticmethod
    def validate_device_code(code):
        return len(code) == 10 and code.isalnum()

    @classmethod
    def update_maintenance_cost(cls, new_cost):
        cls.base_maintenance_cost = new_cost

class ProductionRobot(BaseDevice):
    def __init__(self, device_id, name):
        super().__init__(device_id, name)
        self.completed_products = 0

    def track_performance(self):
        return f"Hiệu suất OEE: {(self.completed_products / (self.operating_hours + 1) * 100):.1f}%"

    def run_diagnostic(self):
        if self.completed_products > 10000:
            return "Cảnh báo: Sản lượng vượt 10,000! Cần bảo dưỡng."
        return "Trạng thái Robot: Bình thường."

class ThermalSensor(BaseDevice):
    def __init__(self, device_id, name):
        super().__init__(device_id, name)
        self.current_temperature = 35.5
        self.safety_threshold = 80.0

    def track_performance(self):
        return f"Biên độ nhiệt: {self.current_temperature} độ C"

    def run_diagnostic(self):
        if self.current_temperature > self.safety_threshold:
            return f"Nguy hiểm: Vượt ngưỡng nhiệt! ({self.current_temperature} > {self.safety_threshold})"
        return "Trạng thái Cảm biến: Bình thường."

class HybridSmartActuator(ProductionRobot, ThermalSensor):
    pass

class MQTTEngineGateway:
    def process_stream(self, device):
        print(f"[Hệ thống MQTT Engine]: Xuất dữ liệu của {device._device_id} qua Cloud.")

def main():
    devices_list = []
    current_device = None

    while True:
        print("\n--- RIKKEI SMART FACTORY IoT SIMULATOR ---")
        print("""
1. Đăng ký & Khởi tạo thiết bị 
2. Xem thông tin & MRO 
3. Check-in giờ 
4. Tự chẩn đoán 
5. Kiểm kê 
6. Xuất dữ liệu 
7. Thoát
              """)
        
        choice = input("Chọn chức năng (1-7): ")

        match choice:
            case '1':
                try:
                    d_type = input("Loại (1:Robot, 2:Sensor, 3:Hybrid): ")
                    code = input("Nhập mã (10 ký tự): ")
                    if not BaseDevice.validate_device_code(code): raise ValueError("ERR-IOT-01")
                    name = input("Tên thiết bị: ")
                    
                    dev_map = {'1': ProductionRobot, '2': ThermalSensor, '3': HybridSmartActuator}
                    if d_type not in dev_map: raise ValueError("ERR-IOT-06")
                    
                    current_device = dev_map[d_type](code, name)
                    devices_list.append(current_device)
                    print(f"[Thành công]: Đăng ký {type(current_device).__name__} thành công!")
                except ValueError as e:
                    print(f"[Lỗi] ({e}): {ERRORS.get(str(e), 'Lỗi không xác định')}")
            case '2':
                if not current_device: print(f"[Lỗi] (ERR-IOT-02): {ERRORS['ERR-IOT-02']}")
                else:
                    print(f"Loại: {type(current_device).__name__}\nMã: {current_device._device_id}")
                    print(f"[Hệ thống MRO]: {' -> '.join([c.__name__ for c in type(current_device).mro()])}")
            case '3':
                try:
                    if not current_device: raise ValueError("ERR-IOT-02")
                    hours = float(input("Số giờ chạy mới: "))
                    current_device.operating_hours += hours
                    print(f"Đã cập nhật. {current_device.track_performance()}")
                except (ValueError, TypeError): print(f"[Lỗi] (ERR-IOT-03): {ERRORS['ERR-IOT-03']}")
            case '4':
                if not current_device: print(f"[Lỗi] (ERR-IOT-02): {ERRORS['ERR-IOT-02']}")
                else: print(f"Kết quả: {current_device.run_diagnostic()}")
            case '5':
                print("Chức năng kiểm kê (__add__, __lt__) đã sẵn sàng.")
            case '6':
                if not current_device: print(f"[Lỗi] (ERR-IOT-02): {ERRORS['ERR-IOT-02']}")
                else:
                    gateway = MQTTEngineGateway()
                    gateway.process_stream(current_device)
            case '7':
                print("Cảm ơn bạn đã sử dụng hệ thống!")
                break
            case _:
                print(f"[Lỗi] (ERR-IOT-06): {ERRORS['ERR-IOT-06']}")

if __name__ == "__main__":
    main()