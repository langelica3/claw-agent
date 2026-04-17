#!/usr/bin/env python3
import json
import os
import sys
from datetime import datetime

TODO_FILE = os.path.expanduser("~/.todo_list.json")


def load_todos():
    if os.path.exists(TODO_FILE):
        with open(TODO_FILE, "r") as f:
            return json.load(f)
    return []


def save_todos(todos):
    with open(TODO_FILE, "w") as f:
        json.dump(todos, f, indent=2)


def add_todo(title):
    todos = load_todos()
    todo = {
        "id": (max(t["id"] for t in todos) + 1) if todos else 1,
        "title": title,
        "done": False,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M")
    }
    todos.append(todo)
    save_todos(todos)
    print(f"✅ Added: [{todo['id']}] {title}")


def list_todos(show_all=False):
    todos = load_todos()
    if not todos:
        print("📋 No todos yet! Add one with: todo add <task>")
        return

    filtered = todos if show_all else [t for t in todos if not t["done"]]
    if not filtered:
        print("🎉 All tasks are done! Use 'todo list --all' to see completed tasks.")
        return

    print(f"\n{'ID':<5} {'Status':<10} {'Created':<18} Title")
    print("-" * 60)
    for t in filtered:
        status = "✔ done" if t["done"] else "○ todo"
        title = t["title"]
        if t["done"]:
            title = f"\033[90m{title}\033[0m"  # gray out done items
        print(f"{t['id']:<5} {status:<10} {t['created_at']:<18} {title}")
    print()


def complete_todo(todo_id):
    todos = load_todos()
    for t in todos:
        if t["id"] == todo_id:
            if t["done"]:
                print(f"ℹ️  Task [{todo_id}] is already done.")
            else:
                t["done"] = True
                save_todos(todos)
                print(f"✔️  Completed: [{todo_id}] {t['title']}")
            return
    print(f"❌ Task [{todo_id}] not found.")


def delete_todo(todo_id):
    todos = load_todos()
    new_todos = [t for t in todos if t["id"] != todo_id]
    if len(new_todos) == len(todos):
        print(f"❌ Task [{todo_id}] not found.")
    else:
        removed = next(t for t in todos if t["id"] == todo_id)
        save_todos(new_todos)
        print(f"🗑️  Deleted: [{todo_id}] {removed['title']}")


def clear_done():
    todos = load_todos()
    remaining = [t for t in todos if not t["done"]]
    removed = len(todos) - len(remaining)
    save_todos(remaining)
    print(f"🧹 Cleared {removed} completed task(s).")


def print_help():
    print("""
🗒️  CLI Todo App

Usage:
  todo add <task title>      Add a new task
  todo list                  List pending tasks
  todo list --all            List all tasks (including done)
  todo done <id>             Mark a task as done
  todo delete <id>           Delete a task
  todo clear-done            Remove all completed tasks
  todo help                  Show this help message

Examples:
  todo add "Buy groceries"
  todo list
  todo done 1
  todo delete 2
""")


def main():
    args = sys.argv[1:]

    if not args or args[0] in ("help", "--help", "-h"):
        print_help()
        return

    command = args[0]

    if command == "add":
        if len(args) < 2:
            print("❌ Usage: todo add <task title>")
            sys.exit(1)
        title = " ".join(args[1:])
        add_todo(title)

    elif command == "list":
        show_all = "--all" in args
        list_todos(show_all=show_all)

    elif command == "done":
        if len(args) < 2 or not args[1].isdigit():
            print("❌ Usage: todo done <id>")
            sys.exit(1)
        complete_todo(int(args[1]))

    elif command == "delete":
        if len(args) < 2 or not args[1].isdigit():
            print("❌ Usage: todo delete <id>")
            sys.exit(1)
        delete_todo(int(args[1]))

    elif command == "clear-done":
        clear_done()

    else:
        print(f"❌ Unknown command: '{command}'. Run 'todo help' for usage.")
        sys.exit(1)


if __name__ == "__main__":
    main()
