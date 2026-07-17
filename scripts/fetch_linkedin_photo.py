import requests, os, re, json, hashlib, urllib.parse

LINKEDIN_URL = "https://www.linkedin.com/in/rosalino-martinez-alban-305586370"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}
STATIC_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static")

def fetch_linkedin_photo():
    """Try multiple methods to get the LinkedIn profile photo."""
    os.makedirs(STATIC_DIR, exist_ok=True)
    
    # Method 1: Try fetching the public profile page and extracting the image
    try:
        resp = requests.get(LINKEDIN_URL, headers=HEADERS, timeout=15, allow_redirects=True)
        if resp.status_code == 200:
            # Look for high-res profile images in the page
            # LinkedIn embeds the image in og:image meta tag
            og_match = re.search(r'<meta\s+property="og:image"\s+content="([^"]+)"', resp.text)
            if og_match:
                img_url = og_match.group(1)
                print(f"[Method 1] Found og:image: {img_url}")
                return download_image(img_url)
            
            # Also try other patterns
            patterns = [
                r'"picture":"(https://media\.licdn\.com[^"]+)"',
                r'profilePhoto.*?(https://media\.licdn\.com[^"\\]+)',
                r'(https://media\.licdn\.com/dms/image/[^"]+profile[^"]*)',
                r'(https://media\.licdn\.com/dms/image/[^"]+photo[^"]*)',
            ]
            for pat in patterns:
                match = re.search(pat, resp.text)
                if match:
                    img_url = match.group(1).replace("\\u002F", "/")
                    print(f"[Method 1] Found pattern match: {img_url}")
                    return download_image(img_url)
            
            # Save page for debugging
            debug_path = os.path.join(STATIC_DIR, "_linkedin_debug.html")
            with open(debug_path, "w", encoding="utf-8") as f:
                f.write(resp.text)
            print(f"[Method 1] No image pattern found. Debug page saved to {debug_path}")
    except Exception as e:
        print(f"[Method 1] Error: {e}")
    
    # Method 2: Try the direct profile photo URL pattern LinkedIn uses
    # LinkedIn uses a specific URL format for profile photos
    username = "rosalino-martinez-alban-305586370"
    possible_urls = [
        f"https://media.licdn.com/dms/image/v2/D5603AQH{username}/profile-displayphoto-shrink_800_800/profile-displayphoto-shrink_800_800/0/1234567890/photo.jpg",
    ]
    for url in possible_urls:
        try:
            resp = requests.head(url, headers=HEADERS, timeout=5)
            if resp.status_code == 200:
                print(f"[Method 2] Direct URL works: {url}")
                return download_image(url)
        except:
            pass
    
    print("[All methods failed] Could not fetch LinkedIn profile photo automatically.")
    print("Please download the photo manually and place it in: static/profile_photo.jpg")
    return None

def download_image(url):
    """Download an image and save as profile_photo."""
    try:
        resp = requests.get(url, headers=HEADERS, timeout=15)
        if resp.status_code == 200:
            content_type = resp.headers.get("content-type", "")
            ext = ".jpg"
            if "png" in content_type:
                ext = ".png"
            elif "webp" in content_type:
                ext = ".webp"
            
            # Remove old profile photos
            for f in os.listdir(STATIC_DIR):
                if f.startswith("profile_photo"):
                    os.remove(os.path.join(STATIC_DIR, f))
            
            out_path = os.path.join(STATIC_DIR, f"profile_photo{ext}")
            with open(out_path, "wb") as f:
                f.write(resp.content)
            print(f"[OK] Saved profile photo to {out_path} ({len(resp.content)} bytes)")
            return f"profile_photo{ext}"
    except Exception as e:
        print(f"[Download error] {e}")
    return None

if __name__ == "__main__":
    result = fetch_linkedin_photo()
    if result:
        print(f"\nProfile photo ready: static/{result}")
    else:
        print("\nManual download needed. Right-click the LinkedIn profile photo and save to static/profile_photo.jpg")
