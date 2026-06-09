from database.db_connection import DBConnection
from views.main_view import MainView


def main():
    db = DBConnection()
    db.initialize_db()
    app = MainView()
    app.mainloop()


if __name__ == "__main__":
    main()
