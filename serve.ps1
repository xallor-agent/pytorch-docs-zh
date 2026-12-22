param([int]$Port = 8216)
python -m http.server $Port --bind 127.0.0.1 -d "$PSScriptRoot/site"
