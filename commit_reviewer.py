#!/usr/bin/env python3
"""
AI Commit Reviewer Agent
Uses Gemini 2.5 Flash to review GitHub commits and post comments
"""

import os
import sys
from datetime import datetime, timedelta
from dotenv import load_dotenv
from github import Github, GithubException
import google.generativeai as genai

# Load environment variables
load_dotenv()

class CommitReviewerAgent:
    def __init__(self):
        """Initialize the agent with GitHub and Gemini credentials"""
        # GitHub setup
        self.github_token = os.getenv('GITHUB_TOKEN')
        self.repo_name = os.getenv('GITHUB_REPO')
        
        if not self.github_token or not self.repo_name:
            raise ValueError("Missing GITHUB_TOKEN or GITHUB_REPO in .env file")
        
        self.github = Github(self.github_token)
        self.repo = self.github.get_repo(self.repo_name)
        
        # Gemini setup
        self.gemini_api_key = os.getenv('GEMINI_API_KEY')
        if not self.gemini_api_key:
            raise ValueError("Missing GEMINI_API_KEY in .env file")
        
        genai.configure(api_key=self.gemini_api_key)
        self.model = genai.GenerativeModel('gemini-2.0-flash-exp')
        
        print(f"✓ Connected to GitHub repo: {self.repo_name}")
        print(f"✓ Gemini AI model initialized: gemini-2.0-flash-exp")
    
    def get_recent_commits(self, days=None, max_commits=None):
        """Fetch recent commits from the repository"""
        if days:
            print(f"\n📥 Fetching commits from the last {days} days...")
            since_date = datetime.now() - timedelta(days=days)
            commits = self.repo.get_commits(since=since_date)
        else:
            print(f"\n📥 Fetching all commits...")
            commits = self.repo.get_commits()
        
        commit_list = []
        try:
            for i, commit in enumerate(commits):
                if max_commits and i >= max_commits:
                    break
                commit_list.append(commit)
        except Exception as e:
            print(f"⚠️  Error fetching commits: {str(e)}")
        
        print(f"✓ Found {len(commit_list)} commits to review")
        return commit_list
    
    def get_commit_diff(self, commit):
        """Get the detailed diff of a commit"""
        try:
            files_changed = []
            for file in commit.files:
                files_changed.append({
                    'filename': file.filename,
                    'status': file.status,
                    'additions': file.additions,
                    'deletions': file.deletions,
                    'changes': file.changes,
                    'patch': file.patch if hasattr(file, 'patch') and file.patch else "Binary file or no diff available"
                })
            return files_changed
        except Exception as e:
            print(f"⚠️  Error getting diff: {str(e)}")
            return []
    
    def review_commit_with_gemini(self, commit):
        """Use Gemini AI to review a commit"""
        try:
            # Get commit details
            files_changed = self.get_commit_diff(commit)
            
            if not files_changed:
                return "No file changes to review."
            
            # Build enhanced prompt for Gemini
            prompt = f"""You are a senior software engineer conducting a thorough code review. Analyze this Git commit with expertise in code quality, security, performance, and best practices.

📋 COMMIT DETAILS:
• Message: {commit.commit.message}
• Author: {commit.commit.author.name}
• Date: {commit.commit.author.date}
• Files Changed: {len(files_changed)}

🔍 CODE CHANGES:
"""
            
            for file_info in files_changed:
                prompt += f"\n{'='*60}\n"
                prompt += f"File: {file_info['filename']} ({file_info['status']})\n"
                prompt += f"Stats: +{file_info['additions']} lines, -{file_info['deletions']} lines\n"
                
                # Add patch/diff if available (limit size)
                patch = file_info['patch']
                if patch and len(patch) < 4000:  # Increased limit
                    prompt += f"\nCode Diff:\n```\n{patch}\n```\n"
                elif patch:
                    prompt += f"\nCode Diff:\n```\n{patch[:4000]}...\n[truncated due to length]\n```\n"
            
            prompt += f"""\n{'='*60}

🎯 REVIEW REQUIREMENTS:
Provide a comprehensive yet concise code review covering:

1. **Summary** (2-3 sentences)
   - What does this commit accomplish?
   - Is the commit message clear and descriptive?

2. **Code Quality** ⭐
   - Code readability and maintainability
   - Naming conventions and code structure
   - Comments and documentation

3. **Potential Issues** ⚠️
   - Bugs, edge cases, or logic errors
   - Security vulnerabilities
   - Performance concerns
   - Error handling gaps

4. **Best Practices** 💡
   - Industry standards adherence
   - Design patterns usage
   - Code reusability
   - Testing considerations

5. **Recommendations** 🚀
   - Specific improvements or refactoring suggestions
   - Alternative approaches if applicable

Use emojis for visual clarity. Be constructive, specific, and actionable. If the code is excellent, acknowledge it! If there are issues, explain why they matter and how to fix them. Keep the total review under 600 words."""
            
            # Generate review using Gemini
            print(f"   🤖 Analyzing with Gemini AI...")
            response = self.model.generate_content(prompt)
            
            return response.text
            
        except Exception as e:
            error_msg = f"Error during AI review: {str(e)}"
            print(f"   ⚠️  {error_msg}")
            return error_msg
    
    def delete_old_ai_comments(self, commit):
        """Delete previous AI-generated comments on a commit"""
        try:
            existing_comments = list(commit.get_comments())
            deleted_count = 0
            
            for comment in existing_comments:
                if "AI Code Review by Gemini" in comment.body or "Automated review generated" in comment.body:
                    try:
                        comment.delete()
                        deleted_count += 1
                    except Exception as e:
                        print(f"   ⚠️  Could not delete comment: {str(e)}")
            
            if deleted_count > 0:
                print(f"   🗑️  Deleted {deleted_count} old AI comment(s)")
            
            return deleted_count
        except Exception as e:
            print(f"   ⚠️  Error checking for old comments: {str(e)}")
            return 0
    
    def post_commit_comment(self, commit, review_text, delete_old=True):
        """Post a comment on a GitHub commit"""
        try:
            # Delete old AI comments first if requested
            if delete_old:
                self.delete_old_ai_comments(commit)
            
            # Format the comment
            comment = f"""🤖 **AI Code Review by Gemini 2.5 Flash**

{review_text}

---
*Automated review generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
"""
            
            # Post comment to the commit
            commit.create_comment(comment)
            print(f"   ✓ Comment posted successfully")
            return True
            
        except GithubException as e:
            print(f"   ⚠️  GitHub API error: {e.data.get('message', str(e))}")
            return False
        except Exception as e:
            print(f"   ⚠️  Error posting comment: {str(e)}")
            return False
    
    def review_commits(self, days=None, max_commits=None, skip_existing=False, delete_old_comments=True, start_from=0):
        """Main method to review commits and post comments
        
        Args:
            days: Number of days to look back (None = all commits)
            max_commits: Maximum number of commits to review (None = all)
            skip_existing: Skip commits that already have AI reviews
            delete_old_comments: Delete previous AI comments before posting new ones
            start_from: Start reviewing from this commit number (0-indexed, 0 = first commit)
        """
        print("\n" + "="*60)
        print("🚀 Starting AI Commit Review Agent")
        print("="*60)
        
        # Get recent commits
        all_commits = self.get_recent_commits(days=days, max_commits=None)
        
        if not all_commits:
            print("\n📭 No commits found to review.")
            return
        
        # Apply start_from and max_commits filters
        total_commits = len(all_commits)
        if start_from >= total_commits:
            print(f"\n⚠️  start_from ({start_from}) exceeds total commits ({total_commits})")
            return
        
        # Slice the commits list based on start_from and max_commits
        end_index = start_from + max_commits if max_commits else total_commits
        commits = all_commits[start_from:end_index]
        
        print(f"\n📊 Commit Range: {start_from + 1} to {min(end_index, total_commits)} (out of {total_commits} total)")
        
        # Review each commit
        reviewed_count = 0
        skipped_count = 0
        error_count = 0
        
        for i, commit in enumerate(commits, 1):
            actual_commit_number = start_from + i
            try:
                print(f"\n[{actual_commit_number}/{total_commits}] 📝 Reviewing commit: {commit.sha[:7]}")
                
                # Safely get commit message
                commit_msg = commit.commit.message if commit.commit.message else "No message"
                first_line = commit_msg.split('\n')[0][:70] if commit_msg else "No message"
                print(f"   Message: {first_line}")
                
                # Safely get author
                author_name = commit.commit.author.name if commit.commit.author else "Unknown"
                print(f"   Author: {author_name}")
                
                # Check if already commented (optional)
                if skip_existing:
                    try:
                        existing_comments = list(commit.get_comments())
                        has_ai_comment = any("AI Code Review by Gemini" in comment.body for comment in existing_comments)
                        
                        if has_ai_comment:
                            print(f"   ⏭️  Skipping - already reviewed")
                            skipped_count += 1
                            continue
                    except Exception as e:
                        print(f"   ⚠️  Could not check existing comments: {str(e)}")
                
                # Generate AI review
                review = self.review_commit_with_gemini(commit)
                
                # Post comment (will delete old comments if delete_old_comments=True)
                if self.post_commit_comment(commit, review, delete_old=delete_old_comments):
                    reviewed_count += 1
                else:
                    error_count += 1
                    
            except Exception as e:
                print(f"   ❌ Error processing commit: {str(e)}")
                error_count += 1
                continue
            
            # Be nice to API rate limits
            if i < len(commits):
                import time
                time.sleep(1)
        
        # Summary
        print("\n" + "="*60)
        print("✅ Review Complete!")
        print(f"   Reviewed: {reviewed_count} commits")
        print(f"   Skipped: {skipped_count} commits")
        if error_count > 0:
            print(f"   Errors: {error_count} commits")
        print("="*60 + "\n")


def main():
    """Main entry point"""
    try:
        # Create agent
        agent = CommitReviewerAgent()
        
        # CONFIGURATION OPTIONS:
        # - days: None = all commits, or specify number like 7 for last week
        # - max_commits: Maximum commits to review per run (20 recommended for quota limits)
        # - skip_existing: False = re-review all, True = skip already reviewed
        # - delete_old_comments: True = remove old AI reviews before posting new
        # - start_from: Start from commit number (0 = first commit, 20 = 21st commit, etc.)
        
        print("\n⚙️  Configuration:")
        print("   - Reviewing: 20 commits at a time")
        print("   - Starting from: Commit #0 (first commit)")
        print("   - Delete old AI comments: YES")
        print("   - Skip existing reviews: NO")
        print("\n💡 Tip: To review next batch, change start_from to 20, then 40, etc.")
        
        agent.review_commits(
            days=None,                    # None = all commits (not just recent)
            max_commits=20,               # Review 20 commits at a time
            skip_existing=False,          # Re-review all commits
            delete_old_comments=True,     # Delete old AI comments first
            start_from=0                  # Start from first commit (change to 20, 40, 60, etc.)
        )
        
    except ValueError as e:
        print(f"\n❌ Configuration Error: {str(e)}")
        print("\nPlease check your .env file and ensure all required variables are set.")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected Error: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
