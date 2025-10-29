#!/usr/bin/env python3
"""
Batch review script - reviews commits in batches to avoid quota limits

Usage:
  python review_batch.py           # Reviews commits 1-20
  
  # Edit start_from below to review different batches:
  # start_from=0   -> commits 1-20
  # start_from=20  -> commits 21-40
  # start_from=40  -> commits 41-60
  # etc.
"""
from commit_reviewer import CommitReviewerAgent

def main():
    agent = CommitReviewerAgent()
    
    # CHANGE THIS TO REVIEW DIFFERENT BATCHES
    START_FROM = 32        # Change to 20, 40, 60, etc. for next batches
    BATCH_SIZE = 1       # Number of commits to review
    
    print("\n⚙️  Batch Configuration:")
    print(f"   - Batch size: {BATCH_SIZE} commits")
    print(f"   - Starting from commit: #{START_FROM + 1}")
    print(f"   - Ending at commit: #{START_FROM + BATCH_SIZE}")
    print("   - Delete old AI comments: YES")
    print("   - Skip existing reviews: NO")
    print("\n💡 Tip: To review next batch, change START_FROM to 20, then 40, etc.\n")
    
    agent.review_commits(
        days=None,                      # Review all commits
        max_commits=BATCH_SIZE,         # Review 20 at a time
        skip_existing=False,            # Re-review all
        delete_old_comments=True,       # Delete old reviews
        start_from=START_FROM           # Start position
    )

if __name__ == "__main__":
    main()
