export interface Article {
  id: number
  title: string
  slug: string
  excerpt: string | null
  content: string
  cover_image: string | null
  author: Author
  category: Category
  tags: Tag[]
  created_at: string
  updated_at: string
  reading_time: number
  views: number
  likes: number
  featured: boolean
  is_published: boolean
}

export interface Author {
  id: number
  username: string
  email: string
  name: string | null
  avatar: string | null
  bio: string | null
  is_admin: boolean
  created_at: string
  social?: SocialLinks
}

export interface SocialLinks {
  github?: string
  twitter?: string
  linkedin?: string
  email?: string
  website?: string
}

export interface Category {
  id: number
  name: string
  slug: string
  description: string | null
  color: string
  icon: string
  created_at: string
}

export interface Tag {
  id: number
  name: string
  slug: string
  color: string
  created_at: string
}

export interface ArchiveItem {
  year: number
  month: number
  count: number
  articles: Article[]
}

export interface SearchResult {
  type: 'article' | 'category' | 'tag'
  item: Article | Category | Tag
  relevance: number
}

export interface VisitorStats {
  totalVisitors: number
  todayVisitors: number
  pageViews: number
  avgTimeOnSite: string
}

export interface Stats {
  total_articles: number
  total_views: number
  total_likes: number
  total_categories: number
  total_tags: number
  total_visitors: number
}
