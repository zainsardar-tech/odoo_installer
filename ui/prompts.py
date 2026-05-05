from InquirerPy import inquirer
from InquirerPy.validator import EmptyInputValidator
from typing import List, Dict, Any

class UIPrompts:
    @staticmethod
    def select_odoo_version() -> str:
        return inquirer.select(
            message="Select Odoo version:",
            choices=[
                {"name": "Odoo 14", "value": "14"},
                {"name": "Odoo 15", "value": "15"},
                {"name": "Odoo 16", "value": "16"},
                {"name": "Odoo 17", "value": "17"},
                {"name": "Odoo 18 (Nightly/Dev)", "value": "18"},
                {"name": "Latest nightly/dev branch", "value": "nightly"}
            ],
            default="17"
        ).execute()
    
    @staticmethod
    def select_install_type() -> str:
        return inquirer.select(
            message="Select installation type:",
            choices=[
                {"name": "Developer Mode (optimized for development)", "value": "developer"},
                {"name": "Production Mode (secure & optimized)", "value": "production"},
                {"name": "Custom Mode (manual configuration)", "value": "custom"}
            ]
        ).execute()
    
    @staticmethod
    def confirm(message: str, default: bool = True) -> bool:
        return inquirer.confirm(message=message, default=default).execute()
    
    @staticmethod
    def text(message: str, default: str = "", validate: bool = True) -> str:
        return inquirer.text(
            message=message,
            default=default,
            validate=EmptyInputValidator("This field cannot be empty") if validate else None
        ).execute()
    
    @staticmethod
    def password(message: str) -> str:
        return inquirer.secret(
            message=message,
            validate=EmptyInputValidator("Password cannot be empty")
        ).execute()
    
    @staticmethod
    def select_from_list(message: str, choices: List[Dict]) -> Any:
        return inquirer.select(
            message=message,
            choices=choices
        ).execute()
    
    @staticmethod
    def checkbox(message: str, choices: List[Dict]) -> List[Any]:
        return inquirer.checkbox(
            message=message,
            choices=choices
        ).execute()
