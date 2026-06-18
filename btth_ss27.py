from abc import ABC, abstractmethod

class BaseAccount(ABC):
    """
    Abstract Base Class defined for all account types.
    Cannot be instantiated directly (Edge Case 1).
    """
    bank_name = "Vietcombank"

    def __init__(self, account_number: str, account_name: str):
        self.account_number = account_number
        self.account_name = account_name.strip().upper()  # Chuẩn hóa tên (In hoa, xóa khoảng trắng thừa)
        self.__balance = 0.0  # Private attribute: Đóng gói nghiêm ngặt

    @property
    def balance(self) -> float:
        """Property decorator allow reading private __balance safely without a setter."""
        return self.__balance

    def _update_balance(self, amount: float):
        """Protected method allowing subclasses to safely manipulate the private balance."""
        self.__balance += amount

    @abstractmethod
    def deposit(self, amount: float):
        """Must be implemented by subclasses."""
        pass

    @abstractmethod
    def withdraw(self, amount: float):
        """Must be implemented by subclasses."""
        pass

    # Operator Overloading methods
    def __add__(self, other) -> float:
        """Overload '+' operator to sum balances of two accounts."""
        if not isinstance(other, BaseAccount):
            return NotImplemented  # Edge Case 3: Trả về NotImplemented nếu khác kiểu
        return self.balance + other.balance

    def __lt__(self, other) -> bool:
        """Overload '<' operator to compare balances."""
        if not isinstance(other, BaseAccount):
            return NotImplemented  # Edge Case 3
        return self.balance < other.balance

    @staticmethod
    def validate_account_number(account_number: str) -> bool:
        """Static method: Utility logic that doesn't depend on class or instance state."""
        return account_number.isdigit() and len(account_number) == 10

    @classmethod
    def update_bank_name(cls, new_name: str):
        """Class method: Modifies state affecting all instances."""
        cls.bank_name = new_name


class SavingsAccount(BaseAccount):
    """Account for savings with interest capabilities and early withdrawal penalty."""
    
    def __init__(self, account_number: str, account_name: str, interest_rate: float):
        super().__init__(account_number, account_name) # Gọi constructor của lớp cha
        self.interest_rate = interest_rate

    def deposit(self, amount: float):
        self._update_balance(amount)
        print(f"Nạp tiền thành công! Số dư mới: {self.balance:,.0f} VND")

    def withdraw(self, amount: float):
        # Rút tiền tài khoản tiết kiệm bị phạt 2%
        penalty = amount * 0.02
        total_deduction = amount + penalty

        if self.balance >= total_deduction:
            self._update_balance(-total_deduction)
            print("Rút tiền thành công!")
            print(f"Số tiền rút: {amount:,.0f} VND")
            print(f"Phí phạt rút trước hạn (2%): {penalty:,.0f} VND")
            print(f"Số dư còn lại: {self.balance:,.0f} VND")
        else:
            print("Lỗi: Số dư không đủ để rút và trả phí phạt!")

    def apply_interest(self):
        interest = self.balance * self.interest_rate
        self._update_balance(interest)
        print("--- TÍNH LÃI ĐỊNH KỲ ---")
        print(f"Số dư trước tính lãi: {self.balance - interest:,.0f} VND")
        print(f"Lãi suất năm: {self.interest_rate * 100:.1f}%")
        print(f"Tiền lãi nhận được: +{interest:,.0f} VND")
        print(f"Số dư mới sau khi cộng lãi: {self.balance:,.0f} VND")


class CreditAccount(BaseAccount):
    """Account allowing negative balance up to a specified credit limit."""
    
    def __init__(self, account_number: str, account_name: str, credit_limit: float):
        super().__init__(account_number, account_name)
        self.credit_limit = credit_limit

    def deposit(self, amount: float):
        self._update_balance(amount)
        print(f"Thanh toán dư nợ / Nạp tiền thành công! Số dư mới: {self.balance:,.0f} VND")

    def withdraw(self, amount: float):
        # Edge Case 2: Xử lý thấu chi, không cho phép vượt credit_limit
        if (self.balance - amount) >= -self.credit_limit:
            self._update_balance(-amount)
            print("Rút tiền thành công! (Sử dụng hạn mức thấu chi)")
            print(f"Số tiền rút: {amount:,.0f} VND")
            print(f"Số dư hiện tại: {self.balance:,.0f} VND")
        else:
            print("Lỗi: Vượt quá hạn mức thấu chi cho phép!")


class DigitalPremiumMixin:
    """Mixin class providing independent premium features."""
    
    def cashback_reward(self, amount: float) -> float:
        """Returns 1% cashback for amounts > 5,000,000"""
        if amount > 5000000:
            return amount * 0.01
        return 0.0


class HybridAccount(DigitalPremiumMixin, SavingsAccount):
    """
    Multiple Inheritance Account.
    MRO (Method Resolution Order): HybridAccount -> DigitalPremiumMixin -> SavingsAccount -> BaseAccount -> ABC -> object
    """
    
    def deposit(self, amount: float):
        # Kế thừa hàm nạp tiền gốc
        super().deposit(amount)
        
        # Áp dụng tính năng hoàn tiền từ Mixin
        reward = self.cashback_reward(amount)
        if reward > 0:
            self._update_balance(reward)
            print(f"[Ưu đãi Premium]: Bạn được hoàn tiền 1% ({reward:,.0f} VND) vào tài khoản!")
            print(f"Số dư mới (đã cộng hoàn tiền): {self.balance:,.0f} VND")


class VNPayGateway:
    def execute_pay(self, account: BaseAccount, amount: float):
        print(f"[Hệ thống VNPay]: Đang kết nối tới tài khoản {account.account_number}...")
        account.withdraw(amount)

class ViettelMoneyGateway:
    def execute_pay(self, account: BaseAccount, amount: float):
        print(f"[Viettel Money]: Mã hóa luồng thanh toán cho {account.account_number}...")
        account.withdraw(amount)

class FakeInvalidGateway:
    """Gateway lỗi dùng để test Edge Case 4"""
    def check_balance_only(self):
        pass

def process_payment(payment_gateway, account: BaseAccount, amount: float):
    """Demonstrates Duck Typing and handles Exception (Edge Case 4)."""
    try:
        # Miễn là gateway có hàm execute_pay, hệ thống sẽ chạy
        payment_gateway.execute_pay(account, amount)
        print("Xác thực thanh toán bằng Duck Typing thành công!")
    except AttributeError:
        print("Lỗi: Cổng thanh toán không hợp lệ hoặc chưa được tích hợp.")


def main():
    accounts = []
    current_account = None

    while True:
        print("\n" + "="*46)
        print("===== VIETCOMBANK DIGIBANK PRO SIMULATOR =====")
        print("1. Mở tài khoản mới (Chọn loại tài khoản)")
        print("2. Xem thông tin & Kiểm tra thứ tự kế thừa (MRO)")
        print("3. Giao dịch Nạp / Rút tiền & Tính điểm thưởng (Đa hình)")
        print("4. Tích lũy / Áp dụng lãi suất định kỳ")
        print("5. Kiểm tra tính năng gộp tài khoản & So sánh (Overloading)")
        print("6. Thanh toán hóa đơn qua Cổng trung gian (Duck Typing)")
        print("7. Thoát chương trình")
        print("="*46)
        
        choice = input("Chọn chức năng (1-7): ").strip()

        if choice == '1':
            print("--- CHỌN LOẠI TÀI KHOẢN ---")
            print("1. Savings Account (Tài khoản Tiết kiệm)")
            print("2. Credit Account (Tài khoản Tín dụng)")
            print("3. Hybrid Account (Tài khoản Đa năng)")
            acc_type = input("Chọn loại tài khoản (1-3): ").strip()
            
            acc_num = input("Nhập số tài khoản 10 chữ số: ").strip()
            if not BaseAccount.validate_account_number(acc_num):
                print("Số tài khoản không hợp lệ! Phải gồm đúng 10 chữ số.")
                continue

            acc_name = input("Nhập tên chủ tài khoản: ").strip()

            if acc_type == '1':
                rate = float(input("Nhập lãi suất năm (ví dụ 0.05): "))
                acc = SavingsAccount(acc_num, acc_name, rate)
                accounts.append(acc)
                current_account = acc
                print("\nMở tài khoản Tiết kiệm thành công!")
                
            elif acc_type == '2':
                limit = float(input("Nhập hạn mức tín dụng (VND): "))
                acc = CreditAccount(acc_num, acc_name, limit)
                accounts.append(acc)
                current_account = acc
                print("\nMở tài khoản Tín dụng thành công!")
                
            elif acc_type == '3':
                rate = float(input("Nhập lãi suất năm (ví dụ 0.06): "))
                acc = HybridAccount(acc_num, acc_name, rate)
                accounts.append(acc)
                current_account = acc
                print("\nMở tài khoản Hybrid thành công!")
            else:
                print("Lựa chọn loại tài khoản không hợp lệ.")
            
            if current_account:
                print(f"Chủ tài khoản: {current_account.account_name}")

        elif choice == '2':
            if not current_account:
                print("Hệ thống chưa có thông tin tài khoản. Vui lòng mở tài khoản ở Chức năng 1 trước.")
                continue
            
            print("--- THÔNG TIN TÀI KHOẢN HIỆN TẠI ---")
            print(f"Loại tài khoản: {current_account.__class__.__name__}")
            print(f"Ngân hàng: {current_account.bank_name}")
            print(f"Số tài khoản: {current_account.account_number}")
            print(f"Chủ tài khoản: {current_account.account_name}")
            print(f"Số dư: {current_account.balance:,.0f} VND")
            
            if hasattr(current_account, 'interest_rate'):
                print(f"Lãi suất: {current_account.interest_rate * 100:.1f}% / năm")
            if hasattr(current_account, 'credit_limit'):
                print(f"Hạn mức tín dụng: {current_account.credit_limit:,.0f} VND")
                
            print("\n[MRO - Method Resolution Order của lớp hiện tại]:")
            for cls in current_account.__class__.__mro__:
                print(f" -> {cls.__name__}")

        elif choice == '3':
            if not current_account:
                print("Vui lòng mở tài khoản trước!")
                continue
            
            print("--- GIAO DỊCH NẠP / RÚT TIỀN ---")
            action = input("1. Nạp tiền\n2. Rút tiền\nChọn giao dịch (1-2): ").strip()
            amount = float(input("Nhập số tiền: "))
            
            # Tính đa hình (Polymorphism): Cùng hàm withdraw/deposit nhưng xử lý khác nhau
            if action == '1':
                current_account.deposit(amount)
            elif action == '2':
                current_account.withdraw(amount)
            else:
                print("Giao dịch không hợp lệ.")

        elif choice == '4':
            if not current_account:
                print("Vui lòng mở tài khoản trước!")
                continue
                
            # Chỉ cho phép tính lãi nếu tài khoản có hàm apply_interest
            if hasattr(current_account, 'apply_interest'):
                current_account.apply_interest()
            else:
                print("Lỗi: Tài khoản Tín dụng không hỗ trợ tích lũy lãi suất định kỳ.")

        elif choice == '5':
            if len(accounts) < 2:
                print("Cần ít nhất 2 tài khoản trong hệ thống để thực hiện tính năng này.")
                continue
            
            print("--- ĐỒNG BỘ & SO SÁNH TÀI KHOẢN (OPERATOR OVERLOADING) ---")
            print(f"Tài khoản hiện tại (A): {current_account.account_name} (Số dư: {current_account.balance:,.0f} VND)")
            
            target_acc_num = input("Chọn số tài khoản đối ứng (B) từ danh sách hệ thống: ").strip()
            target_account = next((a for a in accounts if a.account_number == target_acc_num), None)
            
            if not target_account:
                print("Không tìm thấy tài khoản đối ứng!")
                continue
            
            # Kích hoạt Nạp chồng toán tử (Operator Overloading)
            is_less_than = current_account < target_account # Kích hoạt __lt__
            total_combined = current_account + target_account # Kích hoạt __add__
            
            result_text = "NHỎ HƠN" if is_less_than else "LỚN HƠN HOẶC BẰNG"
            print(f"[Kết quả So sánh (__lt__)]: Số dư tài khoản A {result_text} số dư tài khoản B.")
            print(f"[Kết quả Tổng hợp (__add__)]: Tổng số tiền sở hữu của cả 2 tài khoản là: {total_combined:,.0f} VND.")

        elif choice == '6':
            if not current_account:
                print("Vui lòng mở tài khoản trước!")
                continue
                
            print("--- THANH TOÁN HÓA ĐƠN QUA CỔNG TRUNG GIAN ---")
            print("1. Thanh toán qua VNPay\n2. Thanh toán qua Viettel Money\n3. [Test Lỗi Duck Typing]")
            gw_choice = input("Chọn cổng thanh toán (1-3): ").strip()
            amount = float(input("Nhập số tiền hóa đơn: "))
            
            gateway = None
            if gw_choice == '1': gateway = VNPayGateway()
            elif gw_choice == '2': gateway = ViettelMoneyGateway()
            elif gw_choice == '3': gateway = FakeInvalidGateway()
            
            if gateway:
                process_payment(gateway, current_account, amount)

        elif choice == '7':
            print("Cảm ơn đã trải nghiệm hệ thống Vietcombank Digibank Pro Simulator!")
            break
            
        else:
            print("Lựa chọn không hợp lệ. Vui lòng thử lại.")

if __name__ == "__main__":
    main()