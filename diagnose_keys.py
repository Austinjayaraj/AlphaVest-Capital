import os
import sys

# Add workspace directory to path
sys.path.append(os.getcwd())

from config.settings import report_secrets_status

def main():
    print("==================================================")
    print("🕵️ ALPHAVEST SECRETS DIAGNOSTICS")
    print("==================================================")
    print(report_secrets_status())
    print("==================================================")
    print("Safe check complete. No actual keys were exposed.")

if __name__ == "__main__":
    main()
