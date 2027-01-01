from textwrap import dedent

from src.liturgy_of_the_eucharist.liturgy_of_the_eucharist_models import LiturgyOfTheEucharistResponse


def _clean_text(text: str) -> str:
    return dedent(text).strip()


def get_loi_tien_tung_section_vietnamese() -> LiturgyOfTheEucharistResponse:
    return {
        "title": "LỜI TIỀN TỤNG",
        "content": _clean_text(
            """
            X. Chúa ở cùng anh chị em.
            Đ. Và ở cùng cha.
            X. Hãy nâng tâm hồn lên.
            Đ. Chúng con đang hướng về Chúa.
            X. Hãy tạ ơn Chúa là Thiên Chúa chúng ta.
            Đ. Thật là chính đáng.

            Chủ Tế: Lạy Chúa...tung hô rằng:
            Cộng Đoàn: Thánh! Thánh! Thánh!
            Chúa là Thiên Chúa các đạo binh.
            Trời đất đầy vinh quang Chúa.
            Hoan hô Chúa trên các tầng trời.
            Chúc tụng Đấng ngự đến nhân danh Chúa.
            Hoan hô Chúa trên các tầng trời.
            """
        ),
    }


def get_tung_ho_section_vietnamese() -> LiturgyOfTheEucharistResponse:
    return {
        "title": "TUNG HÔ",
        "content": {
            "Celebrant": "Chủ Tế: Đây là mầu nhiệm đức tin.",
            "Congregation": {
                "A": _clean_text(
                    """
                    Lạy Chúa, chúng con loan truyền Chúa chịu chết,
                    và tuyên xưng Chúa sống lại,
                    cho tới khi Chúa đến.
                    """
                ),
                "B": _clean_text(
                    """
                    Lạy Chúa, mỗi lần ăn bánh và uống chén này,
                    chúng con loan truyền Chúa chịu chết,
                    cho tới khi Chúa đến.
                    """
                ),
                "C": _clean_text(
                    """
                    Lạy Chúa Cứu Thế, Chúa đã dùng thánh giá
                    và sự phục sinh của Chúa để giải thoát chúng con,
                    xin cứu độ chúng con.
                    """
                ),
            },
        },
    }


def get_chinh_nho_nguoi_response_tung_ho_section_vietnamese() -> LiturgyOfTheEucharistResponse:
    return {
        "Celebrant": _clean_text(
            """
            Chủ Tế: Chính nhờ Người, với Người và trong
            Người, mà mọi danh dự và vinh quang đều
            quy về Chúa là Cha toàn năng, trong sự hợp
            nhất của Chúa thánh Thần đến muôn đời.
            """
        ),
        "Congregation": "Cộng Đoàn: Amen.",
    }


def get_nghi_thuc_hiep_le_section_vietnamese() -> LiturgyOfTheEucharistResponse:
    return {
        "title": "NGHI THỨC HIỆP LỄ",
        "content": _clean_text(
            """
            Chủ Tế: Vâng lệnh Chúa Cứu Thế,
            và theo thể thức Người dạy,
            chúng ta dám nguyện rằng:
            Cộng Đoàn: Lạy Cha chúng con ở trên trời,
            chúng con nguyện danh Cha cả sáng,
            Nước Cha trị đến,
            Ý Cha thể hiện dưới đất cũng như trên trời.
            Xin Cha cho chúng con hôm nay lương thực hằng ngày,
            và tha nợ chúng con
            như chúng con cũng tha kẻ có nợ chúng con;
            xin chớ để chúng con sa chước cám dỗ,
            nhưng cứu chúng con cho khỏi sự dữ.

            Chủ Tế: Lạy Chúa, xin cứu chúng con khỏi
            mọi sự dữ, xin đoái thương... và ngày trở lại
            của Chúa Giêsu Kitô, Ðấng Cứu Ðộ chúng con.
            Cộng Đoàn: Vì vương quyền, uy lực và vinh
            quang là của Chúa đến muôn đời.

            Chủ Tế: Lạy Chúa Giêsu Kitô, Chúa đã nói
            với các Tông đồ rằng: “Thầy để lại bình an
            cho các con, Thầy ban bình an của Thầy cho
            các con”. Xin đừng chấp tội chúng con... và
            hợp nhất theo thánh ý Chúa. Chúa hằng sống
            và hiển trị muôn đời.
            Cộng Đoàn: Amen.
            """
        ),
    }


def get_chuc_binh_an_response_nghi_thuc_hiep_le_section_vietnamese() -> LiturgyOfTheEucharistResponse:
    return {
        "title": "CHÚC BÌNH AN",
        "content": _clean_text(
            """
            Chủ Tế: Bình an của Chúa hằng ở cùng anh chị em.
            Cộng Đoàn: Và ở cùng cha.
            Chủ tế: Anh chị em hãy chúc bình an cho nhau.
            """
        ),
    }


def get_lay_chien_thien_chua_response_nghi_thuc_hiep_le_section_vietnamese() -> LiturgyOfTheEucharistResponse:
    return {
        "title": "LẠY CHIÊN THIÊN CHÚA",
        "content": _clean_text(
            """
            Cộng Đoàn: Lạy Chiên Thiên Chúa, Đấng xóa tội trần gian:
            xin thương xót chúng con.
            Lạy Chiên Thiên Chúa, Đấng xóa tội trần gian:
            xin thương xót chúng con.
            Lạy Chiên Thiên Chúa, Đấng xóa tội trần gian:
            xin ban bình an cho chúng con.
            """
        ),
    }


def get_day_chien_thien_chua_response_nghi_thuc_hiep_le_section_vietnamese() -> LiturgyOfTheEucharistResponse:
    return {
        "Celebrant": _clean_text(
            """
            Chủ Tế: Ðây Chiên Thiên Chúa, đây Ðấng
            xóa tội trần gian, phúc cho ai được mời đến
            dự tiệc Chiên Thiên Chúa.
            """
        ),
        "Congregation": _clean_text(
            """
            Cộng Đoàn: Lạy Chúa, con chẳng đáng Chúa
            ngự vào nhà con, nhưng xin Chúa phán một
            lời, thì linh hồn con sẽ lành mạnh.
            """
        ),
    }


def get_anima_christi_prayer_response_ca_hiep_le_section_english() -> LiturgyOfTheEucharistResponse:
    return {
        "title": "ANIMA CHRISTI (PRAYER AFTER COMMUNION)",
        "content": _clean_text(
            """
            Soul of Christ, sanctify me.
            Body of Christ, save me.
            Blood of Christ, embolden me.
            Water from the side of Christ, wash me.
            Passion of Christ, strengthen me.
            O good Jesus, hear me.
            Within your wounds hide me.
            Never permit me to be parted from you.
            From the evil enemy defend me.
            At the hour of my death call me
            and bid me come to you,
            that with your Saints I may praise you
            for age upon age.
            Amen.
            """
        ),
    }


def get_nghi_thuc_ket_le_section_vietnamese() -> LiturgyOfTheEucharistResponse:
    return {
        "title": "NGHI THỨC KẾT LỄ",
        "content": _clean_text(
            """
            Chủ tế: Chúa ở cùng anh chị em.
            Cộng Đoàn: Và ở cùng cha.
            Chủ tế: Xin Thiên Chúa toàn năng là Cha, và
            Con, và Thánh Thần ban phúc lành cho anh chị em.
            Cộng Đoàn: Amen.
            Chủ tế: Lễ xong, chúc anh chị em đi bình an.
            """
        ),
    }


def get_lam_dau_thanh_gia_postmass_nghi_thuc_ket_le_section_vietnamese() -> LiturgyOfTheEucharistResponse:
    return {
        "title": "LÀM DẤU THÁNH GIÁ",
        "content": _clean_text(
            """
            X: Lạy Chúa chúng con, vì dấu Thánh giá,
            xin chữa chúng con cho khỏi kẻ thù.
            Nhân danh Cha và Con và Thánh Thần.
            Đ: Amen.

            Cộng Đoàn: Lạy Chúa Giêsu! Chúng con thờ lạy Chúa.
            """
        ),
    }
