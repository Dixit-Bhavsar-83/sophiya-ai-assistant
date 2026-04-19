from models import get_db_connection
import re

class CommandService:
    def __init__(self):
        self.contacts = self.load_contacts()
    
    def load_contacts(self):
        """Load contacts from database"""
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT name, phone FROM contacts")
        contacts = {row['name'].lower(): row for row in cursor.fetchall()}
        conn.close()
        return contacts
    
    def execute_command(self, command: str) -> dict:
        """Process smart commands"""
        command_lower = command.lower()
        
        # Call command
        if "call" in command_lower:
            return self.handle_call_command(command)
        
        # Open app
        elif "open" in command_lower or "launch" in command_lower:
            return self.handle_open_command(command)
        
        # Search
        elif any(word in command_lower for word in ["search", "google", "find"]):
            return self.handle_search_command(command)
        
        # Reminder
        elif "remind" in command_lower:
            return self.handle_reminder_command(command)
        
        else:
            return {"action": "unknown", "message": "Command processed"}
    
    def handle_call_command(self, command: str) -> dict:
        """Handle call commands like 'call Rahul'"""
        name_match = re.search(r'call (\w+)', command.lower())
        if name_match:
            name = name_match.group(1).title()
            contact = self.contacts.get(name.lower())
            
            if contact:
                return {
                    "action": "call",
                    "contact": contact['name'],
                    "phone": contact['phone'],
                    "status": "calling"
                }
            else:
                return {
                    "action": "call",
                    "error": "Contact not found",
                    "suggestions": list(self.contacts.keys())
                }
        return {"action": "call", "error": "No contact specified"}
    
    def handle_open_command(self, command: str) -> dict:
        """Handle app opening"""
        apps = {
            "youtube": "https://youtube.com",
            "whatsapp": "https://web.whatsapp.com",
            "gmail": "https://gmail.com",
            "calculator": "calc"
        }
        
        for app, url in apps.items():
            if app in command.lower():
                return {"action": "open_app", "app": app, "url": url}
        
        return {"action": "open_app", "error": "App not found"}
    
    def handle_search_command(self, command: str) -> dict:
        query = command.replace("search", "").replace("google", "").strip()
        return {
            "action": "search",
            "query": query,
            "url": f"https://google.com/search?q={query}"
        }
    
    def handle_reminder_command(self, command: str) -> dict:
        return {
            "action": "reminder",
            "message": "Reminder functionality coming soon!",
            "command": command
        }