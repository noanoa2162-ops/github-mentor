from agent import run_agent

def main():
    print("🤖 Hello from github-mentor!")
    
    # בחרתי פה ריפוזיטורי לדוגמה שיש בו המון issues למתחילים
    repo_input = "freeCodeCamp/freeCodeCamp" 
    
    print(f"\nUser: Find me a beginner issue in {repo_input}\n")
    print("-" * 50)
    
    response = run_agent(f"Find me a good beginner issue to solve in {repo_input}")
    
    print("\n" + "-" * 50)
    print("\n" + response)

if __name__ == "__main__":
    def main():
        print("🤖 Hello from github-mentor!")
        print("Tell me which repo you want to contribute to (e.g., owner/repo).")