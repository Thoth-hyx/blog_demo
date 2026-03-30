import sqlite3
import os

db_path = os.path.join(os.path.dirname(__file__), 'blog.db')
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("=== 检查数据库内容 ===\n")

cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()
print(f"数据库表: {[t[0] for t in tables]}\n")

cursor.execute("SELECT id, title, is_published FROM articles")
articles = cursor.fetchall()
print(f"文章数量: {len(articles)}")
for article in articles:
    print(f"  - ID: {article[0]}, 标题: {article[1]}, 已发布: {article[2]}")

cursor.execute("SELECT id, name FROM categories")
categories = cursor.fetchall()
print(f"\n分类数量: {len(categories)}")
for cat in categories:
    print(f"  - ID: {cat[0]}, 名称: {cat[1]}")

cursor.execute("SELECT id, username, is_admin FROM users")
users = cursor.fetchall()
print(f"\n用户数量: {len(users)}")
for user in users:
    print(f"  - ID: {user[0]}, 用户名: {user[1]}, 管理员: {user[2]}")

conn.close()
