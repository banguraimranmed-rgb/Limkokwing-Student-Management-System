
APP_STYLE = """
/* GENERAL APPLICATION */
QWidget {
    background-color: #F4F7FB;
    color: #26364D;
    font-family: 'Segoe UI';
    font-size: 10pt;
}

QMainWindow {
    background-color: #F4F7FB;
}

/* SIDEBAR */
QFrame#Sidebar {
    background-color: #142B4A;
    border: none;
}

QLabel#Brand {
    color: #FFFFFF;
    font-size: 18pt;
    font-weight: bold;
    padding: 14px;
}

QLabel#SidebarText {
    color: #DCE7F3;
    padding: 9px 14px;
}

/* BUTTONS */
QPushButton {
    background-color: #087F8C;
    color: white;
    border: none;
    border-radius: 7px;
    padding: 9px 16px;
    font-weight: 600;
}

QPushButton:hover {
    background-color: #066873;
}

QPushButton:pressed {
    background-color: #04535C;
}

QPushButton:disabled {
    background-color: #AAB8C8;
    color: #EAF0F5;
}

/* SIDEBAR NAVIGATION BUTTONS */
QPushButton#NavButton {
    background-color: transparent;
    color: #E2EAF7;
    text-align: left;
    padding: 11px 15px;
    border-radius: 6px;
}

QPushButton#NavButton:hover {
    background-color: #254364;
    color: white;
}

/* INPUT FIELDS */
QLineEdit, QComboBox, QDateEdit,
QSpinBox, QDoubleSpinBox {
    background-color: white;
    color: #26364D;
    border: 1px solid #D6DEEA;
    border-radius: 6px;
    padding: 8px;
    min-height: 18px;
}

QLineEdit:focus, QComboBox:focus,
QDateEdit:focus, QSpinBox:focus,
QDoubleSpinBox:focus {
    border: 2px solid #087F8C;
}

/* TABLES */
QTableWidget {
    background-color: white;
    alternate-background-color: #F4F8FC;
    color: #26364D;
    border: 1px solid #E0E6EF;
    gridline-color: #EAF0F5;
    selection-background-color: #D5EEEE;
    selection-color: #142B4A;
}

QHeaderView::section {
    background-color: #142B4A;
    color: white;
    padding: 10px;
    border: none;
    font-weight: bold;
}

/* GROUP BOXES */
QGroupBox {
    background-color: white;
    border: 1px solid #E0E6EF;
    border-radius: 9px;
    margin-top: 12px;
    padding: 12px;
    font-weight: 600;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 5px;
    color: #142B4A;
}

/* TABS */
QTabBar::tab {
    background-color: #E8EEF5;
    color: #26364D;
    padding: 10px 18px;
    margin-right: 3px;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
}

QTabBar::tab:selected {
    background-color: #087F8C;
    color: white;
}

QTabBar::tab:hover {
    background-color: #D5EEEE;
    color: #142B4A;
}
"""
