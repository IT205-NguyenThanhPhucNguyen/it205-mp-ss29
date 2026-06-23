import abc
import logging
import re

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("RikkeiFactory")

class BaseDevice(abc.ABC):
    factory_name = "Rikkei Smart Factory"
    base_maintenance_cost = 1000000

    def __init__(self, device_code: str, device_name: str):
        self._device_code = device_code
        self._device_name = device_name.strip().upper()
        self.__operating_hours = 0.0

    @property
    def device_code(self):
        return self._device_code

    @property
    def device_name(self):
        return self._device_name

    @device_name.setter
    def device_name(self, value: str):
        self._device_name = value.strip().upper()

    @property
    def operating_hours(self):
        return self.__operating_hours

    def add_hours(self, hours: float):
        if hours < 0:
            raise ValueError()
        self.__operating_hours += hours

    @abc.abstractmethod
    def track_performance(self) -> float:
        pass

    @abc.abstractmethod
    def run_diagnostic(self) -> str:
        pass

    def __add__(self, other):
        if not isinstance(other, BaseDevice):
            print("[Lỗi] (ERR-IOT-04): Lỗi kiểu dữ liệu! Không thể thực hiện toán tử với đối tượng ngoài hệ thống.")
            return None
        return self.operating_hours + other.operating_hours

    def __lt__(self, other):
        if not isinstance(other, BaseDevice):
            print("[Lỗi] (ERR-IOT-04): Lỗi kiểu dữ liệu! Không thể thực hiện toán tử với đối tượng ngoài hệ thống.")
            return False
        return self.operating_hours < other.operating_hours

    @staticmethod
    def validate_device_code(device_code: str) -> bool:
        if len(device_code) != 10:
            return False
        if not re.match(r'^[A-Za-z]', device_code):
            return False
        return True

    @classmethod
    def update_maintenance_cost(cls, new_cost: float):
        cls.base_maintenance_cost = new_cost


class ProductionRobot(BaseDevice):
    def __init__(self, device_code: str, device_name: str):
        super().__init__(device_code, device_name)
        self.completed_products = 0

    def track_performance(self) -> float:
        if self.operating_hours == 0:
            return 0.0
        return round((self.completed_products / (self.operating_hours * 300)) * 100, 1)

    def run_diagnostic(self) -> str:
        if self.completed_products > 10000:
            return f"[Cảnh báo hệ thống]: Thiết bị phát hiện trạng thái bất thường!\nKết quả chẩn đoán: Cần bảo dưỡng do sản lượng vượt ngưỡng (Hiện tại: {self.completed_products} sản phẩm)\nĐịnh mức chi phí bảo trì hệ thống dự kiến: {self.base_maintenance_cost:,} VND"
        return f"Hệ thống hoạt động ổn định. Định mức chi phí bảo trì hệ thống dự kiến: {self.base_maintenance_cost:,} VND"


class ThermalSensor(BaseDevice):
    def __init__(self, device_code: str, device_name: str):
        super().__init__(device_code, device_name)
        self.current_temperature = 25.0
        self.safety_threshold = 80.0

    def track_performance(self) -> float:
        return round(abs(self.current_temperature - 25.0), 1)

    def run_diagnostic(self) -> str:
        if self.current_temperature > self.safety_threshold:
            return f"[Cảnh báo hệ thống]: Thiết bị phát hiện trạng thái bất thường!\nKết quả chẩn đoán: Nguy hiểm: Vượt ngưỡng nhiệt! (Nhiệt độ hiện tại: {self.current_temperature} độ C / Ngưỡng an toàn: {self.safety_threshold} độ C)\nĐịnh mức chi phí bảo trì hệ thống dự kiến: {self.base_maintenance_cost:,} VND"
        return f"Hệ thống hoạt động ổn định. Định mức chi phí bảo trì hệ thống dự kiến: {self.base_maintenance_cost:,} VND"


class HybridSmartActuator(ProductionRobot, ThermalSensor):
    def __init__(self, device_code: str, device_name: str):
        super().__init__(device_code, device_name)
        ThermalSensor.__init__(self, device_code, device_name)

    def track_performance(self) -> float:
        return ProductionRobot.track_performance(self)

    def run_diagnostic(self) -> str:
        robot_diag = ProductionRobot.run_diagnostic(self)
        sensor_diag = ThermalSensor.run_diagnostic(self)
        if "bất thường" in robot_diag:
            return robot_diag
        if "bất thường" in sensor_diag:
            return sensor_diag
        return f"Hệ thống lai hoạt động ổn định. Định mức chi phí bảo trì hệ thống dự kiến: {self.base_maintenance_cost:,} VND"


class MQTTEngineGateway:
    def process_stream(self, device_code: str) -> str:
        print("[Hệ thống MQTT Engine]: Đang khởi tạo băng thông kết nối dữ liệu IoT...")
        return f"Xác thực cổng ngoại vi bằng Duck Typing thành công!\nDữ liệu của thiết bị {device_code} đã được đóng gói và xuất chuỗi luồng thành công."


class ERPReportGateway:
    def process_stream(self, device_code: str) -> str:
        print("[Hệ thống ERP Gateway]: Đang kết nối cơ sở dữ liệu quản trị doanh nghiệp...")
        return f"Xác thực cổng ngoại vi bằng Duck Typing thành công!\nDữ liệu của thiết bị {device_code} đã được đồng bộ vào hệ thống ERP."


def export_telemetry_data(data_gateway, device_object):
    if not hasattr(data_gateway, "process_stream") or not callable(getattr(data_gateway, "process_stream")):
        print("[Lỗi] (ERR-IOT-05): Xung đột kiến trúc! Không thể xuất dữ liệu do cấu hình cổng ngoại vi không tương thích.")
        return
    result = data_gateway.process_stream(device_object.device_code)
    print(result)


def main():
    devices_list = []
    current_device = None

    while True:
        print("\n--- RIKKEI SMART FACTORY IOT SIMULATOR ---")
        print("1. Đăng ký & Khởi tạo thiết bị IoT mới")
        print("2. Xem thông tin thiết bị & Thứ tự kế thừa (MRO)")
        print("3. Check-in giờ vận hành & Cập nhật chỉ số hiệu suất")
        print("4. Thực thi quy trình tự chẩn đoán kỹ thuật")
        print("5. Cộng gộp thời gian tải & So sánh hao mòn")
        print("6. Xuất dữ liệu vận hành ra Cổng ngoại vi")
        print("7. Thoát chương trình")
        
        choice = input("Chọn chức năng (1-7): ").strip()

        match choice:
            case "1":
                print("\n--- ĐĂNG KÝ THIẾT BÝ IOT MỚI ---")
                print("1. Production Robot (Robot sản xuất lắp ráp)")
                print("2. Thermal Sensor (Cảm biến nhiệt độ)")
                print("3. Hybrid Smart Actuator (Thiết bị truyền động lai)")
                type_choice = input("Chọn phân loại thiết bị (1-3): ").strip()
                
                if type_choice not in ["1", "2", "3"]:
                    print("[Lỗi] (ERR-IOT-06): Lựa chọn không hợp lệ!")
                    continue
                
                code = input("Nhập mã thiết bị 10 ký tự: ").strip()
                if not BaseDevice.validate_device_code(code):
                    print("[Lỗi] (ERR-IOT-01): Mã thiết bị không hợp lệ! Phải gồm đúng 10 ký tự và bắt đầu bằng tiền tố quy định.")
                    continue
                
                name = input("Nhập tên thiết bị: ")
                
                match type_choice:
                    case "1":
                        current_device = ProductionRobot(code, name)
                        print(f"[Thành công]: Đăng ký Robot sản xuất thành công!\nTên thiết bị: {current_device.device_name}")
                    case "2":
                        current_device = ThermalSensor(code, name)
                        print(f"[Thành công]: Đăng ký Cảm biến nhiệt độ thành công!\nTên thiết bị: {current_device.device_name}")
                    case "3":
                        current_device = HybridSmartActuator(code, name)
                        print(f"[Thành công]: Đăng ký Thiết bị lai Hybrid thành công!\nTên thiết bị: {current_device.device_name}")
                
                devices_list.append(current_device)

            case "2" | "3" | "4" | "5" | "6" if current_device is None:
                print("[Lỗi] (ERR-IOT-02): Thao tác bị từ chối! Hệ thống chưa có thông tin thiết bị hoạt động.")

            case "2":
                print("\n--- THÔNG TIN THIẾT BỊ HIỆN TẠI ---")
                print(f"Loại thiết bị: {type(current_device).__name__}")
                print(f"Nhà máy: {current_device.factory_name}")
                print(f"Mã thiết bị: {current_device.device_code}")
                print(f"Tên thiết bị: {current_device.device_name}")
                print(f"Số giờ vận hành: {current_device.operating_hours} giờ")
                
                if isinstance(current_device, ProductionRobot):
                    print(f"Sản phẩm hoàn thành: {current_device.completed_products} sản phẩm")
                if isinstance(current_device, ThermalSensor):
                    print(f"Nhiệt độ hiện tại: {current_device.current_temperature} độ C")
                    
                mro_chain = [cls.__name__ for cls in type(current_device).__mro__]
                print(f"[Hệ thống MRO]: {' -> '.join(mro_chain)}")

            case "3":
                print("\n--- GHI NHẬN SỐ LIỆU VẬN HÀNH ---")
                try:
                    hours_in = input("Nhập số giờ chạy mới phát sinh: ").strip()
                    hours = float(hours_in)
                    if hours <= 0:
                        raise ValueError()
                    
                    if isinstance(current_device, ProductionRobot):
                        prod_in = input("Nhập số lượng sản phẩm hoàn thành mới bổ sung: ").strip()
                        prod = int(prod_in)
                        if prod < 0:
                            raise ValueError()
                        current_device.completed_products += prod
                        
                    if isinstance(current_device, ThermalSensor):
                        temp_in = input("Nhập thông số nhiệt độ hiện tại ghi nhận được: ").strip()
                        temp = float(temp_in)
                        current_device.current_temperature = temp

                    current_device.add_hours(hours)
                    print("[Thành công]: Đã cập nhật số liệu vận hành.")
                    print(f"Tổng số giờ chạy tích lũy: {current_device.operating_hours} giờ.")
                    
                    if isinstance(current_device, ProductionRobot):
                        print(f"Chỉ số hiệu suất thiết bị tổng thể (OEE): {current_device.track_performance()}%")
                    elif isinstance(current_device, ThermalSensor):
                        print(f"Biên độ nhiệt độ biến động: {current_device.track_performance()} độ C")
                        
                except ValueError:
                    print("[Lỗi] (ERR-IOT-03): Định dạng dữ liệu sai! Giá trị nhập vào phải là số lớn hơn 0.")

            case "4":
                print("\n--- QUY TRÌNH TỰ CHẨN ĐOÁN LỖI KỸ THUẬT ---")
                print(current_device.run_diagnostic())

            case "5":
                print("\n--- KIỂM KÊ & SO SÁNH TẢI (OPERATOR OVERLOADING) ---")
                print(f"Thiết bị hiện tại (A): {current_device.device_code} (Số giờ chạy: {current_device.operating_hours} giờ)")
                
                other_devices = [d for d in devices_list if d.device_code != current_device.device_code]
                if not other_devices:
                    print("[Hệ thống]: Không tìm thấy thiết bị đối ứng nào khác trong danh sách quản lý để so sánh.")
                    continue
                    
                print("Danh sách thiết bị đối ứng khả dụng:")
                for i, d in enumerate(other_devices):
                    print(f"{i + 1}. {d.device_code} ({d.device_name} - Số giờ chạy: {d.operating_hours} giờ)")
                    
                idx_in = input("Chọn số thứ tự thiết bị đối ứng (B): ").strip()
                try:
                    idx = int(idx_in) - 1
                    if idx < 0 or idx >= len(other_devices):
                        raise ValueError()
                    target_device = other_devices[idx]
                    
                    if current_device < target_device:
                        print(f"[Kết quả So sánh (__lt__)]: Hao mòn (số giờ chạy) của thiết bị A ÍT HƠN thiết bị B.")
                    else:
                        print(f"[Kết quả So sánh (__lt__)]: Hao mòn (số giờ chạy) của thiết bị A KHÔNG ÍT HƠN thiết bị B.")
                        
                    total_hours = current_device + target_device
                    if total_hours is not None:
                        print(f"[Kết quả Tổng hợp (__add__)]: Tổng thời gian tải vận hành của cả 2 thiết bị là: {total_hours} giờ.")
                except ValueError:
                    print("[Lỗi] (ERR-IOT-06): Lựa chọn không hợp lệ!")

            case "6":
                print("\n--- XUẤT DỮ LIỆU VẬN HÀNH RA CỔNG NGOẠI VI ---")
                print("1. Xuất dữ liệu qua cổng MQTT (Cloud Stream)")
                print("2. Đồng bộ số liệu vào hệ thống quản trị ERP")
                gate_choice = input("Chọn cổng kết nối ngoại vi (1-2): ").strip()
                
                match gate_choice:
                    case "1":
                        gateway = MQTTEngineGateway()
                        export_telemetry_data(gateway, current_device)
                    case "2":
                        gateway = ERPReportGateway()
                        export_telemetry_data(gateway, current_device)
                    case _:
                        print("[Lỗi] (ERR-IOT-06): Lựa chọn không hợp lệ!")

            case "7":
                print("Cảm ơn bạn đã sử dụng hệ thống Quản lý Thiết bị Rikkei Smart Factory IoT Pro!")
                break

            case _:
                print("[Lỗi] (ERR-IOT-06): Lựa chọn không hợp lệ! Vui lòng nhập đúng số thứ tự chức năng từ 1 đến 7.")

if __name__ == "__main__":
    main()