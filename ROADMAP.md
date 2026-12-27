# Roadmap

Small tasks, done in order. Each one gets its own commit.

## Website

- [x] 1. Set up the website (`b4a7e45`)
- [x] 2. Header, menu and themes (`17f8197`)
- [x] 3. APK upload box (`56eafee`)
- [x] 4. Report page with a sample report (`c545270`)
- [x] 5. My scans and page states (`7501b59`)

## Scanner

- [x] 6. Open an APK safely and read its name, package and version
- [x] 7. Check debug mode, backups and old Android versions
- [x] 8. Check for unencrypted HTTP, including the network security file
- [x] 9. Check for screens and services that other apps can open
- [x] 10. Check for sensitive permissions
- [x] 11. Check for passwords and API keys left in the app
- [x] 12. Check how the app is signed
- [x] 13. Work out the score and build the full report

## Backend

- [x] 14. Add an API that accepts an APK and returns a report
- [x] 15. Run each scan with a memory and time limit
- [x] 16. Save reports, and delete each APK after its scan

## Finish

- [x] 17. Connect the website to the backend
- [x] 18. Let people delete a report
- [x] 19. Test everything with real apps and fix what breaks
- [ ] 20. Put Sentra online
