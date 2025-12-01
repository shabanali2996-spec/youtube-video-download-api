# YouTube Video Download API (Flask)

## Endpoints

### 1) /video_info
POST { "url": "https://youtu.be/ID" }

### 2) /available_resolutions
POST { "url": "https://youtu.be/ID" }

### 3) /download
POST {
  "url": "https://youtu.be/ID",
  "resolution": "720p"
}
