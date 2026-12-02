from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

doc = Document()

style = doc.styles["Normal"]
style.font.name = "Times New Roman"
style.font.size = Pt(12)

title = doc.add_heading("OS 101 - Final Activity 1", level=0)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER

sub = doc.add_paragraph()
sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = sub.add_run("File Systems: Concepts and Comparison")
run.bold = True
run.font.size = Pt(13)

doc.add_paragraph("")

content = [
    ("1. File Systems and Their Importance",
     [
         "A file system is basically the way an operating system keeps track of the files in a storage device. Without it, data would just be random ones and zeroes sitting on the disk and the computer would have no idea where your document or picture is saved. The file system is the one responsable for organizing folders, storing files, retrieving them when you open them, and protecting them with permissions. It also keeps the metadata, wich is the information about the file like the name, size, date created, and location.",
         "When it comes to organizing, file systems use a structure of directories and sub directories so that we can find our files easily instead of scrolling thru thousands of items. For storing, it decides how the data is broken into clusters or blocks and how it is written on the disk. For retrieval, it uses pointers and file tables so the OS knows exactly wich blocks to read when you double click a file. And for protection, file systems support permissions, encryption, and auditing so that only authorized users can access or modify certain files.",
         "Now for the comparison. FAT32 is the oldest one out of the three and almost every device supports it, but it has a big limitation because a single file can only be up to 4 gigabytes and it has no journaling or security features. exFAT was made for flash drives and memory cards, it can handle huge files, it is lighter than NTFS, but it has no encryption or permissions so it is not very secure. NTFS is the standard in Windows, it supports journaling, file permissions, encryption with EFS, compression, and very large partition sizes, tho it does not work well on some other systems like old Mac or Linux without extra tools.",
         "As an example, FAT32 would be best if you need to plug a USB drive into an old car stereo, an old printer, or a gaming console, beacuse those devices usually only read FAT32. exFAT is the right choice when you are moving a big video file, like a 10 gigabyte movie, between a Windows laptop and a Mac using a portable SSD, because it is compatible with both and has no file size limit. NTFS is the most appropriate for the main hard drive of a Windows computer, or for an external drive where you want to set permissions and encrypt sensitive school or work files.",
     ]),
    ("2. Windows and Linux File Systems",
     [
         "Windows and Linux use different file systems, and honestly this is one of the biggest reasons why a drive sometimes does not show up when you plug it into another computer. Windows mainly uses NTFS and FAT32, while Linux usually uses EXT2, EXT3, EXT4, XFS, and Btrfs. NTFS is Windows default and it has journaling, permissions, compression, and encryption, but it is propietary so Linux can only read and write it with some limitations. FAT32 is very old, widely compatible, but it has the 4GB file limit and no security at all.",
         "On the Linux side, EXT2 is the simplest one and it has no journaling, wich means if the power goes out the disk can easily get corrupted, but it is fast and uses less space. EXT3 is just EXT2 with journaling added, so it is more reliable, but it is slower and does not support some newer features. EXT4 is the most commonly used today in Linux, it supports huge storage sizes, delayed allocation, better journaling, and it is both fast and reliable. XFS is great for large files and parallel input output, so servers and media editing machines often use it. Btrfs is the newer one, it has snapshots, built in compression, and RAID support, tho some people say it is still not very stable for everyday use.",
         "In terms of journaling, NTFS, EXT3, EXT4, XFS, and Btrfs all have it, while FAT32 and EXT2 do not. Journaling matters a lot because it records changes before they happen, so after a crash the OS can recover quickly instead of scanning the whole disk. For file permissions, NTFS uses an access control list and Linux uses the classic rwx permissions plus groups, and Linux is generally considered stricter and more flexible for servers. Compression and storage capacity also differ, NTFS can compress files and supports up to 256TB, EXT4 goes up to 1EB theoreticaly but practically around 64TB per filesystem, and XFS and Btrfs are built for really large volumes.",
         "In my opinion, the most important characteristics for modern computing are journaling, strong file permissions, and support for large storage sizes. Journaling protects us from data loss during sudden power failures, wich happens more often than people think. Good permissions keep the system secure, especially now that almost everyone is connected to a network. And large capacity support matters because files, videos, and backups are getting bigger every year. Reliability and security should always come first, because a fast file system is useless if your data is gone.",
     ]),
]

for question, paragraphs in content:
    h = doc.add_heading(question, level=1)
    for run in h.runs:
        run.font.color.rgb = RGBColor(0, 0, 0)
    for p in paragraphs:
        para = doc.add_paragraph(p)
        para.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        para.paragraph_format.space_after = Pt(10)
    doc.add_paragraph("")

out = r"C:\Users\User\Desktop\kbc_pythondjango\OS 101 - Final Activity 1.docx"
doc.save(out)
print("saved:", out)
