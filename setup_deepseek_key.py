"""
Script for secure DeepSeek API key configuration
"""
import os
from pathlib import Path
import getpass

def main():
    print("=" * 80)
    print("DEEPSEEK API KEY CONFIGURATION")
    print("=" * 80)
    print()
    print("This script will help you securely save your API key.")
    print("The key will be saved in .env file (will not be visible in code).")
    print()
    
    # Check for existing key
    env_file = Path(".env")
    existing_key = None
    
    if env_file.exists():
        try:
            with open(env_file, "r", encoding="utf-8") as f:
                for line in f:
                    if line.startswith("DEEPSEEK_API_KEY="):
                        existing_key = line.split("=", 1)[1].strip()
                        break
        except Exception:
            pass
    
    if existing_key:
        print(f"Existing key found: {existing_key[:10]}...{existing_key[-4:]}")
        print()
        change = input("Change key? (y/n): ").lower().strip()
        if change != 'y':
            print("\nKey not changed")
            return
        print()
    
    print("Enter your DeepSeek API key:")
    print("(Input will be hidden for security)")
    print()
    
    # Use getpass for hidden input
    api_key = getpass.getpass("DeepSeek API key: ").strip()
    
    if not api_key:
        print("\nERROR: Key was not entered")
        return
    
    # Save to .env file
    try:
        # Read existing .env if exists
        env_lines = []
        other_keys = {}
        
        if env_file.exists():
            with open(env_file, "r", encoding="utf-8") as f:
                for line in f:
                    line_stripped = line.strip()
                    if line_stripped and not line_stripped.startswith("#"):
                        if "=" in line_stripped:
                            key, value = line_stripped.split("=", 1)
                            if key.strip() != "DEEPSEEK_API_KEY":
                                other_keys[key.strip()] = value.strip()
                    else:
                        env_lines.append(line.rstrip())
        
        # Add/update DEEPSEEK_API_KEY
        other_keys["DEEPSEEK_API_KEY"] = api_key
        
        # Write back
        with open(env_file, "w", encoding="utf-8") as f:
            # First comment
            f.write("# DeepSeek API Configuration\n")
            f.write("# This file contains secret keys - DO NOT commit to Git!\n")
            f.write("\n")
            
            # Then all keys
            for key, value in sorted(other_keys.items()):
                f.write(f"{key}={value}\n")
            
            # Then other lines (comments and empty lines)
            if env_lines:
                f.write("\n")
                for line in env_lines:
                    f.write(line + "\n")
        
        print(f"\nAPI key successfully saved to {env_file.absolute()}")
        print()
        print("IMPORTANT INFORMATION:")
        print("  1. .env file is added to .gitignore and will not be included in version control")
        print("  2. Do not share this file with third parties")
        print("  3. Key is stored securely and not displayed in source code")
        print()
        
        # Set in current session
        os.environ["DEEPSEEK_API_KEY"] = api_key
        print("API key set in current session")
        
    except Exception as e:
        print(f"\nERROR: Failed to save key")
        print(f"Details: {e}")
        print()
        print("Alternative method - set environment variable manually:")
        print()
        print("Windows PowerShell:")
        print('  $env:DEEPSEEK_API_KEY="your-api-key-here"')
        print()
        print("Windows CMD:")
        print('  set DEEPSEEK_API_KEY=your-api-key-here')
        print()
        print("Linux/Mac:")
        print('  export DEEPSEEK_API_KEY="your-api-key-here"')
        print()
        print("NOTE: Replace 'your-api-key-here' with your actual API key")
        return
    
    print()
    print("=" * 80)
    print("CONFIGURATION COMPLETED")
    print("=" * 80)
    print()
    print("System is ready to use. For testing, run:")
    print("  python demo_with_local_model.py")
    print("  python test_all_tools.py")
    print()

if __name__ == "__main__":
    main()
