#!/bin/bash
# unsched.sh <videoId> : 予約を外して非公開のまま残す
TOK=$(curl -s https://oauth2.googleapis.com/token -d client_id=$YT_CLIENT_ID -d client_secret=$YT_CLIENT_SECRET -d refresh_token=$YT_REFRESH_TOKEN_CHOKOTTO -d grant_type=refresh_token | python3 -c "import sys,json;print(json.load(sys.stdin)['access_token'])")
curl -s -X PUT "https://www.googleapis.com/youtube/v3/videos?part=status" -H "Authorization: Bearer $TOK" -H "Content-Type: application/json" -d "{\"id\":\"$1\",\"status\":{\"privacyStatus\":\"private\",\"publishAt\":null,\"selfDeclaredMadeForKids\":false}}" | python3 -c "import sys,json;j=json.load(sys.stdin);print('UNSCHED',j.get('id'),j.get('status',{}).get('privacyStatus'),j.get('status',{}).get('publishAt'),j.get('error',{}).get('message'))"
