Set-Location -Path "C:\Users\Admin\Desktop\clone-pjj-tax-legal-22dec"
Start-Process -FilePath "chrome.exe" -ArgumentList "http://localhost:3000"
Start-Process -FilePath "powershell.exe" -ArgumentList "reflex run" -NoNewWindow