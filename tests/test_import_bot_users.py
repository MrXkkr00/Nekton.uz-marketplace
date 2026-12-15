import sqlite3

from django.core.management import call_command

from customers.models import Customer


def make_bot_db(path):
    con = sqlite3.connect(path)
    con.execute("CREATE TABLE Users (id INTEGER PRIMARY KEY, user_id varchar(255), user_name varchar(255), "
                "name varchar(255), phone_nomer varchar(255), date_enter varchar(255))")
    con.executemany("INSERT INTO Users (user_id, user_name, name, phone_nomer, date_enter) VALUES (?,?,?,?,?)", [
        ("111", "ali", "Ali", "+998901112233", "2025-04-01"),
        ("222", None, "Vali", "998901112244", "2025-04-02"),
        ("333", "x", "NoPhone", "abc", None),
    ])
    con.commit()
    con.close()


def test_import_bot_users(db, tmp_path):
    path = tmp_path / "bot.sqlite3"
    make_bot_db(path)
    call_command("import_bot_users", "--db-url", f"sqlite:///{path}")
    assert Customer.objects.count() == 3
    assert Customer.objects.get(telegram_id=111).phone == "+998901112233"
    assert Customer.objects.get(telegram_id=333).phone is None
    call_command("import_bot_users", "--db-url", f"sqlite:///{path}")
    assert Customer.objects.count() == 3


def test_phone_owned_by_other_customer_not_duplicated(db, tmp_path):
    Customer.objects.create(phone="+998901112233", full_name="From Excel")
    path = tmp_path / "bot.sqlite3"
    make_bot_db(path)
    call_command("import_bot_users", "--db-url", f"sqlite:///{path}")
    c = Customer.objects.get(phone="+998901112233")
    assert c.telegram_id == 111 and Customer.objects.count() == 3
