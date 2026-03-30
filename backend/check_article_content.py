import sqlite3
import os

db_path = os.path.join(os.path.dirname(__file__), 'blog.db')
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("=== 检查文章内容 ===\n")

cursor.execute("SELECT id, title, slug, is_published, LENGTH(content) as content_len FROM articles")
articles = cursor.fetchall()
print(f"文章数量: {len(articles)}")
for article in articles:
    print(f"  - ID: {article[0]}")
    print(f"    标题: {article[1]}")
    print(f"    Slug: {article[2]}")
    print(f"    已发布: {article[3]}")
    print(f"    内容长度: {article[4]} 字符")
    print()

cursor.execute("SELECT id, title, content FROM articles LIMIT 1")
sample = cursor.fetchone()
if sample:
    print(f"示例文章内容 (前500字符):")
    print(sample[2][:500] if sample[2] else "内容为空")
    print()

conn.close()
