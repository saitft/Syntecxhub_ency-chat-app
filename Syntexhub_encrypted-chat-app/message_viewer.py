"""
Message Log Viewer
Utility to view and analyze chat messages from the log file
"""

import csv
import json
import sys
from datetime import datetime
from collections import defaultdict
from logging_utils import MessageLogger


class MessageViewer:
    """View and analyze message logs"""

    def __init__(self, log_file='./logs/messages.log'):
        """
        Initialize message viewer
        
        Args:
            log_file: Path to message log file
        """
        self.log_file = log_file
        self.messages = self._read_messages()

    def _read_messages(self):
        """Read all messages from log file"""
        messages = []
        try:
            with open(self.log_file, 'r') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    messages.append(row)
        except FileNotFoundError:
            print(f"Log file not found: {self.log_file}")
        except Exception as e:
            print(f"Error reading log file: {e}")
        
        return messages

    def show_all_messages(self):
        """Display all messages in formatted way"""
        if not self.messages:
            print("No messages found")
            return

        print("\n" + "="*80)
        print("CHAT MESSAGE LOG")
        print("="*80 + "\n")

        for msg in self.messages:
            timestamp = msg.get('timestamp', '')
            username = msg.get('username', 'Unknown')
            msg_type = msg.get('message_type', 'chat')
            content = msg.get('message_content', '')

            if msg_type == 'system':
                print(f"[{timestamp}] >>> SYSTEM: {content}")
            else:
                print(f"[{timestamp}] {username}: {content}")

        print("\n" + "="*80 + "\n")

    def show_messages_by_user(self, username):
        """
        Show messages from specific user
        
        Args:
            username: Username to filter by
        """
        user_messages = [m for m in self.messages if m.get('username') == username]

        if not user_messages:
            print(f"No messages from {username}")
            return

        print(f"\nMessages from {username}:")
        print("-" * 60)

        for msg in user_messages:
            timestamp = msg.get('timestamp', '')
            content = msg.get('message_content', '')
            print(f"[{timestamp}] {content}")

        print(f"\nTotal messages: {len(user_messages)}\n")

    def show_statistics(self):
        """Show chat statistics"""
        if not self.messages:
            print("No messages found")
            return

        # Count by user
        user_counts = defaultdict(int)
        user_first_msg = {}
        user_last_msg = {}

        for msg in self.messages:
            username = msg.get('username', 'Unknown')
            if username != 'SYSTEM':
                user_counts[username] += 1

                timestamp = msg.get('timestamp', '')
                if username not in user_first_msg:
                    user_first_msg[username] = timestamp
                user_last_msg[username] = timestamp

        print("\n" + "="*60)
        print("CHAT STATISTICS")
        print("="*60)
        print(f"\nTotal messages: {len(self.messages)}")
        print(f"Unique users: {len(user_counts)}")

        print("\nMessages per user:")
        print("-" * 40)
        for username in sorted(user_counts.keys()):
            count = user_counts[username]
            first = user_first_msg.get(username, 'N/A')
            last = user_last_msg.get(username, 'N/A')
            print(f"  {username:20} {count:4} messages")
            print(f"    First: {first}")
            print(f"    Last:  {last}")

        print("\n" + "="*60 + "\n")

    def export_json(self, output_file='chat_export.json'):
        """
        Export messages to JSON format
        
        Args:
            output_file: Output file path
        """
        try:
            with open(output_file, 'w') as f:
                json.dump(self.messages, f, indent=2)
            print(f"Exported {len(self.messages)} messages to {output_file}")
        except Exception as e:
            print(f"Error exporting to JSON: {e}")

    def search_messages(self, keyword):
        """
        Search for messages containing keyword
        
        Args:
            keyword: Keyword to search for (case-insensitive)
        """
        keyword_lower = keyword.lower()
        matching = [m for m in self.messages 
                   if keyword_lower in m.get('message_content', '').lower()]

        if not matching:
            print(f"No messages containing '{keyword}'")
            return

        print(f"\nFound {len(matching)} messages containing '{keyword}':")
        print("-" * 60)

        for msg in matching:
            timestamp = msg.get('timestamp', '')
            username = msg.get('username', 'Unknown')
            content = msg.get('message_content', '')
            print(f"[{timestamp}] {username}: {content}")

        print()


def main():
    """Main function"""
    if len(sys.argv) < 2:
        print("Usage: python message_viewer.py <command> [args]")
        print("\nCommands:")
        print("  all              - Show all messages")
        print("  user <username>  - Show messages from specific user")
        print("  stats            - Show statistics")
        print("  search <keyword> - Search for messages")
        print("  export <file>    - Export to JSON")
        print("\nExample:")
        print("  python message_viewer.py all")
        print("  python message_viewer.py user alice")
        print("  python message_viewer.py search 'hello'")
        sys.exit(1)

    viewer = MessageViewer()
    command = sys.argv[1]

    if command == 'all':
        viewer.show_all_messages()
    elif command == 'user' and len(sys.argv) > 2:
        viewer.show_messages_by_user(sys.argv[2])
    elif command == 'stats':
        viewer.show_statistics()
    elif command == 'search' and len(sys.argv) > 2:
        viewer.search_messages(sys.argv[2])
    elif command == 'export':
        output_file = sys.argv[2] if len(sys.argv) > 2 else 'chat_export.json'
        viewer.export_json(output_file)
    else:
        print(f"Unknown command: {command}")
        sys.exit(1)


if __name__ == '__main__':
    main()
