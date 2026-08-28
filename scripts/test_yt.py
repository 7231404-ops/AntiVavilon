from googleapiclient.discovery import build

API_KEY = "AQ.Ab8RN6IkOSJVQofl74UFJezsK2WNkyRKoJAwDd3aaROY3fYJvA"
youtube = build('youtube', 'v3', developerKey=API_KEY)

request = youtube.search().list(q='Python', part='snippet', maxResults=1)
response = request.execute()

print(response)
