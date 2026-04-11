# Smart File Intelligence — User Guide 📘

Welcome to the **Smart File Intelligence** system! This guide will help you get the most out of the application, whether you're using the desktop app, the command line, or the web interface.

---

## 🚀 1. Windows App (Recommended)

The simplest way to use the system is via the Windows GUI.

### **Getting Started**
1.  **Download**: Get the latest `SmartFileIntelGUI-win.zip` from the [Releases](https://github.com/khushi-singh1108/smart-file-intelligence/releases) page.
2.  **Extract**: Right-click the zip and select **Extract All...**.
3.  **Launch**: Double-click `SmartFileIntelGUI.exe`.

### **How to Organize**
-   **Step 1**: Click **Select folder...** and pick the directory with your messy files.
-   **Step 2** (Optional): Check **Dry run**. Use this to see a preview of what would happen without actually moving any files.
-   **Step 3**: Click **Start organizing**.
-   **Step 4**: Review the progress in the log window.

---

## 📁 2. Where do my files go?

The app analyzes your files and moves them into organized category folders *inside the original folder*.

**Common Categories:**
-   **Career**: Resumes, CVs, cover letters, job applications.
-   **Finance**: Invoices, bills, receipts, banks statements.
-   **Study**: Lecture notes, assignments, university documents.
-   **Media**: Images, Videos, and Audio files grouped by type.
-   **Documents**: PDFs, Word docs, and Spreadsheets that don't fit above.

---

## 🛠️ 3. Troubleshooting & Logs

If something goes wrong (e.g., a file is "in use"), details are recorded in the logs.

-   **Log Location**: Check the `logs/app.log` file in the application directory.
-   **Permission Errors**: Ensure you have permission to write to the folder you are organizing.
-   **File in Use**: Close any open files (like Word docs or PDFs) before starting the organization process.

---

## 🛡️ 4. Safety & Privacy

-   **Dry Run**: Always use Dry Run for your first time to ensure the results are what you expect.
-   **Timestamp Renaming**: To prevent any data loss, the system renames files with a timestamp (e.g., `resume_20231027_1030.pdf`) if a file with the same name already exists in the destination.
-   **Privacy**: Classification happens locally or via the OpenAI API (if configured). No file content is ever uploaded; only filenames are sent for classification.

---

<p align="center">Thank you for using Smart File Intelligence! 👋</p>
