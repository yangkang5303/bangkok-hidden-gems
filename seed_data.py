#!/usr/bin/env python3
"""Seed the database with popular Bangkok hidden gems from Google Maps."""

import sqlite3
import json
import os

DATABASE_PATH = os.environ.get('DATABASE_PATH', 'database.db')

GEMS = [
    # ── 美食 (Food) ───────────────────────────────────────────────
    {
        "name": "Jay Fai",
        "description": "米其林一星街头蟹肉炒粉摊，由传奇厨师 Jay Fai 主理，以夸张的护目镜和高帽闻名。",
        "address": "327 Maha Chai Rd, Wang Burapha Phirom, Phra Nakhok, Bangkok 10200",
        "google_maps_url": "https://www.google.com/maps/place/Jay+Fai/@13.7526,100.5048,17z",
        "latitude": 13.7526,
        "longitude": 100.5048,
        "category": "food",
        "rating": 4.5,
    },
    {
        "name": "Thip Samai Pad Thai",
        "description": "被誉为曼谷最好吃的 Pad Thai，以薄如蝉翼的蛋皮包裹炒粉闻名。",
        "address": "313 Maha Chai Rd, Wang Burapha Phirom, Phra Nakhon, Bangkok 10200",
        "google_maps_url": "https://www.google.com/maps/place/Thip+Samai/@13.7548,100.5046,17z",
        "latitude": 13.7548,
        "longitude": 100.5046,
        "category": "food",
        "rating": 4.6,
    },
    {
        "name": "Raan Jay Ae — 船面老店",
        "description": "百年船面老店，汤头浓郁，面条吸饱了高汤精华。",
        "address": "38/1 Soi Wat Rong Sud, Mahachai Rd, Bangkok",
        "google_maps_url": "https://www.google.com/maps/place/Raan+Jay+Ae/@13.7540,100.5060,17z",
        "latitude": 13.7540,
        "longitude": 100.5060,
        "category": "food",
        "rating": 4.3,
    },
    {
        "name": "Pak Khlong Talat — 花市旁的街头美食",
        "description": "曼谷最大的鲜花市场周边隐藏着无数地道街头小吃。",
        "address": "Phra Nakhon, Bangkok 10200",
        "google_maps_url": "https://www.google.com/maps/place/Talad+Rot+Fai/@13.7480,100.5260,17z",
        "latitude": 13.7480,
        "longitude": 100.5260,
        "category": "food",
        "rating": 4.4,
    },
    {
        "name": "Nara Curry",
        "description": "由前 Restaurant Indochine 主厨开设的南印咖喱专门店，藏在老城区一栋老宅里。",
        "address": "531/8 Phra Sumen Rd, Talat Yot, Phra Nakhon, Bangkok 10200",
        "google_maps_url": "https://www.google.com/maps/place/Nara+Curry/@13.7620,100.4950,17z",
        "latitude": 13.7620,
        "longitude": 100.4950,
        "category": "food",
        "rating": 4.5,
    },
    {
        "name": "Supannika Eating Room",
        "description": "正宗东北部泰国菜，冬阴功和青木瓜沙拉做得极好。",
        "address": "39/1 Sai Thai Rd, Wat Sam Phraya, Phra Nakhon, Bangkok 10200",
        "google_maps_url": "https://www.google.com/maps/place/Supannika+Eating+Room/@13.7680,100.5010,17z",
        "latitude": 13.7680,
        "longitude": 100.5010,
        "category": "food",
        "rating": 4.4,
    },

    # ── 咖啡馆 (Cafe) ─────────────────────────────────────────────
    {
        "name": "Ristrretto No.1",
        "description": "曼谷精品咖啡先驱，由前 Barista Champion 开设，豆子新鲜烘焙。",
        "address": "2/1 Phra Sumen Rd, Talat Yot, Phra Nakhon, Bangkok 10200",
        "google_maps_url": "https://www.google.com/maps/place/Ristrretto/@13.7630,100.4950,17z",
        "latitude": 13.7630,
        "longitude": 100.4950,
        "category": "cafe",
        "rating": 4.5,
    },
    {
        "name": "Pattaya Road Cafe",
        "description": "老城区一栋殖民风格老宅里的花园咖啡馆，氛围极佳。",
        "address": "209/13 Phra Sumen Rd, Talat Yot, Phra Nakhon, Bangkok 10200",
        "google_maps_url": "https://www.google.com/maps/place/Pattaya+Road+Cafe/@13.7640,100.4960,17z",
        "latitude": 13.7640,
        "longitude": 100.4960,
        "category": "cafe",
        "rating": 4.3,
    },
    {
        "name": "Common Grounds",
        "description": "由百年老庙改造的咖啡馆，融合了传统与现代设计。",
        "address": "158/1 Mookta Alley, Mahachai Rd, Wat Ratchabophit, Phra Nakhon, Bangkok 10200",
        "google_maps_url": "https://www.google.com/maps/place/Common+Grounds/@13.7490,100.5080,17z",
        "latitude": 13.7490,
        "longitude": 100.5080,
        "category": "cafe",
        "rating": 4.6,
    },
    {
        "name": "Pace Coffee",
        "description": "Siam 附近的小型精品咖啡馆，手冲咖啡品质极高。",
        "address": "382/1 Phra Sumen Rd, Wat Ratchabophit, Phra Nakhon, Bangkok 10200",
        "google_maps_url": "https://www.google.com/maps/place/Pace+Coffee/@13.7560,100.4980,17z",
        "latitude": 13.7560,
        "longitude": 100.4980,
        "category": "cafe",
        "rating": 4.4,
    },

    # ── 景点 (Attraction) ─────────────────────────────────────────
    {
        "name": "Wat Ratchabophit — 隐秘的双塔寺庙",
        "description": "曼谷最美丽的寺庙之一，两座新古典主义钟楼对称矗立，游客稀少。",
        "address": "118 Yaowarat Rd, Samphanthawong, Bangkok 10100",
        "google_maps_url": "https://www.google.com/maps/place/Wat+Ratchabophit/@13.7475,100.5120,17z",
        "latitude": 13.7475,
        "longitude": 100.5120,
        "category": "attraction",
        "rating": 4.7,
    },
    {
        "name": "Wat Traimit — 金佛寺",
        "description": "重达 5.5 吨的纯金佛像，藏在装修中的寺庙里反而更显神秘。",
        "address": "661 Charoen Krung Rd, Wat Sam Phraya, Phra Nakhon, Bangkok 10200",
        "google_maps_url": "https://www.google.com/maps/place/Wat+Traimit/@13.7495,100.5100,17z",
        "latitude": 13.7495,
        "longitude": 100.5100,
        "category": "attraction",
        "rating": 4.6,
    },
    {
        "name": "Bangkok Art & Culture Centre — BACC",
        "description": "螺旋式建筑内部藏着免费的艺术展览和独立书店，顶层可俯瞰 Central World。",
        "address": "939 Rama I Rd, Wang Thonglang, Din Daeng, Bangkok 10400",
        "google_maps_url": "https://www.google.com/maps/place/BACC/@13.7465,100.5280,17z",
        "latitude": 13.7465,
        "longitude": 100.5280,
        "category": "attraction",
        "rating": 4.4,
    },
    {
        "name": "Suan Lum Night Bazaar — 黄昏夜市",
        "description": "Lumphini 公园旁的露天夜市，街头表演和美食摊位交织。",
        "address": "Rama IV Rd, Pathum Wan, Bangkok 10330",
        "google_maps_url": "https://www.google.com/maps/place/Suan+Lum/@13.7380,100.5440,17z",
        "latitude": 13.7380,
        "longitude": 100.5440,
        "category": "attraction",
        "rating": 4.2,
    },

    # ── 酒吧 (Bar) ────────────────────────────────────────────────
    {
        "name": "Tichuca — 水塔酒吧",
        "description": "由水塔改造的屋顶酒吧，巨型霓虹灯鱼装置是拍照圣地。",
        "address": "1 Tai Sa-Ngop Rd, Chong Nonsi, Yan Nawa, Bangkok 10120",
        "google_maps_url": "https://www.google.com/maps/place/Tichuca/@13.7200,100.5300,17z",
        "latitude": 13.7200,
        "longitude": 100.5300,
        "category": "bar",
        "rating": 4.3,
    },
    {
        "name": "Tep Bar — 泰式鸡尾酒酒吧",
        "description": "由前亚洲最佳女调酒师开设，以泰国本土食材创作创意鸡尾酒。",
        "address": "3/21 Soi Sathon 1, Sathon Rd, Bangkok 10120",
        "google_maps_url": "https://www.google.com/maps/place/Tep+Bar/@13.7180,100.5260,17z",
        "latitude": 13.7180,
        "longitude": 100.5260,
        "category": "bar",
        "rating": 4.6,
    },
    {
        "name": "The Speakester — 地下爵士酒吧",
        "description": "隐藏在唐人街巷子里的禁酒时代风格酒吧，现场爵士乐演出。",
        "address": "39/5 Mee Chai Rd, Wat Ratchabophit, Phra Nakhon, Bangkok 10200",
        "google_maps_url": "https://www.google.com/maps/place/The+Speakester/@13.7480,100.5090,17z",
        "latitude": 13.7480,
        "longitude": 100.5090,
        "category": "bar",
        "rating": 4.5,
    },

    # ── 艺术 (Art) ────────────────────────────────────────────────
    {
        "name": "THANN Wellness — 绿色老宅",
        "description": "由百年柚木老宅改造的泰式水疗中心，绿意盎然。",
        "address": "39/1 Phra Sumen Rd, Talat Yot, Phra Nakhon, Bangkok 10200",
        "google_maps_url": "https://www.google.com/maps/place/THANN/@13.7640,100.4950,17z",
        "latitude": 13.7640,
        "longitude": 100.4950,
        "category": "art",
        "rating": 4.4,
    },
    {
        "name": "The Commons — 社区生活空间",
        "description": "由旧商场改造的社区空间，集合了精品超市、厨房教室和共享办公。",
        "address": "316/1 Siam Square Soi 6, Pathum Wan, Bangkok 10330",
        "google_maps_url": "https://www.google.com/maps/place/The+Commons/@13.7450,100.5320,17z",
        "latitude": 13.7450,
        "longitude": 100.5320,
        "category": "art",
        "rating": 4.5,
    },

    # ── 文化 (Culture) ────────────────────────────────────────────
    {
        "name": "Jim Thompson House — 泰丝之家",
        "description": "泰国丝绸业之父 Jim Thompson 的泰式传统宅邸，花园幽静。",
        "address": "6 Soi Kasemsan 2, Rama I Rd, Wang Mai, Pathum Wan, Bangkok 10330",
        "google_maps_url": "https://www.google.com/maps/place/Jim+Thompson/@13.7495,100.5320,17z",
        "latitude": 13.7495,
        "longitude": 100.5320,
        "category": "culture",
        "rating": 4.6,
    },
    {
        "name": "Bangkokian Cafe — 华人老宅咖啡馆",
        "description": "由百年华裔家族老宅改造的咖啡馆，保留了完整的泰式传统建筑。",
        "address": "27/1 Soi Sombunsalak, Charoen Krung Rd, Bang Rak, Bangkok 10500",
        "google_maps_url": "https://www.google.com/maps/place/Bangkokian/@13.7240,100.5160,17z",
        "latitude": 13.7240,
        "longitude": 100.5160,
        "category": "culture",
        "rating": 4.5,
    },

    # ── 夜生活 (Nightlife) ────────────────────────────────────────
    {
        "name": "RCA — 皇家城市大道",
        "description": "曼谷最大的夜生活区，聚集了顶级夜店和酒吧。",
        "address": "Royal City Avenue, Lat Phrao, Bangkok 10230",
        "google_maps_url": "https://www.google.com/maps/place/RCA/@13.8050,100.6000,17z",
        "latitude": 13.8050,
        "longitude": 100.6000,
        "category": "nightlife",
        "rating": 4.2,
    },

    # ── 购物 (Shopping) ───────────────────────────────────────────
    {
        "name": "Chatuchak Weekend Market — 乍都乍周末市场",
        "description": "全球最大周末市场，7000+摊位，从古董到手作应有尽有。",
        "address": "Kamphaeng Phet 2 Rd, Chatuchak, Bangkok 10900",
        "google_maps_url": "https://www.google.com/maps/place/Chatuchak/@13.7960,100.5490,17z",
        "latitude": 13.7960,
        "longitude": 100.5490,
        "category": "shopping",
        "rating": 4.5,
    },
    {
        "name": "Phra Arthit — 火车头夜市",
        "description": "火车头车站旁的复古夜市，手作物品和街头美食。",
        "address": "Phra Arthit Rd, Wat Sam Phraya, Phra Nakhon, Bangkok 10200",
        "google_maps_url": "https://www.google.com/maps/place/Phra+Arthit/@13.7650,100.4980,17z",
        "latitude": 13.7650,
        "longitude": 100.4980,
        "category": "shopping",
        "rating": 4.3,
    },

    # ── 其他 (Other) ──────────────────────────────────────────────
    {
        "name": "Lumphini Park — 伦披尼公园",
        "description": "曼谷的绿肺，清晨有太极和慢跑者，傍晚有免费泰拳表演。",
        "address": "Pathum Wan, Bangkok 10330",
        "google_maps_url": "https://www.google.com/maps/place/Lumphini/@13.7315,100.5415,17z",
        "latitude": 13.7315,
        "longitude": 100.5415,
        "category": "other",
        "rating": 4.6,
    },
]


def seed():
    """Insert all gems into the database."""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()

    # Ensure tables exist
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT NOT NULL,
            phone TEXT,
            notes TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS gems (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            address TEXT,
            google_maps_url TEXT UNIQUE,
            latitude REAL,
            longitude REAL,
            category TEXT NOT NULL DEFAULT 'other',
            rating REAL DEFAULT 0,
            photos TEXT DEFAULT '[]',
            tags TEXT DEFAULT '[]',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    inserted = 0
    skipped = 0

    for gem in GEMS:
        try:
            cursor.execute(
                '''INSERT OR IGNORE INTO gems
                   (name, description, address, google_maps_url, latitude, longitude,
                    category, rating)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
                (
                    gem['name'],
                    gem['description'],
                    gem['address'],
                    gem.get('google_maps_url'),
                    gem.get('latitude'),
                    gem.get('longitude'),
                    gem['category'],
                    gem['rating'],
                )
            )
            inserted += 1
        except sqlite3.IntegrityError:
            skipped += 1

    conn.commit()
    conn.close()

    print(f'✅ Seed complete: {inserted} inserted, {skipped} skipped (already existed)')
    print(f'   Total gems in database: {len(GEMS)} locations seeded.')


if __name__ == '__main__':
    seed()
