import os
import shutil
import csv
from datetime import datetime
from pathlib import Path
from collections import defaultdict
import time
import sys

# ANSI Color codes for Dark Console Theme (Bonus Feature)
class Colors:
    """ANSI color codes for terminal styling"""
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'
    
    @staticmethod
    def disable():
        """Disable colors"""
        for attr in dir(Colors):
            if not attr.startswith('_'):
                setattr(Colors, attr, '')


class ProgressBar:
    """Progress Bar Implementation (Bonus Feature)"""
    
    @staticmethod
    def show(current, total, prefix='', length=30):
        """Display progress bar"""
        percent = ("{0:.1f}").format(100 * (current / float(total)))
        filled = int(length * current // total)
        bar = '█' * filled + '-' * (length - filled)
        print(f'\r{prefix} |{bar}| {percent}% ({current}/{total})', end='')
        if current == total:
            print()


class FileOrganizer:
    """Smart File Organizer System"""
    
    # File extension mapping
    EXTENSION_MAP = {
        'Images': ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.svg', '.ico', '.webp', '.tiff'],
        'Documents': ['.pdf', '.doc', '.docx', '.txt', '.xlsx', '.xls', '.pptx', '.ppt', '.csv'],
        'Videos': ['.mp4', '.avi', '.mkv', '.mov', '.flv', '.wmv', '.webm', '.m4v'],
        'Audio': ['.mp3', '.wav', '.flac', '.aac', '.ogg', '.wma', '.m4a', '.aiff'],
        'Archives': ['.zip', '.rar', '.7z', '.tar', '.gz', '.bz2', '.iso'],
        'Programs': ['.exe', '.msi', '.app', '.dmg', '.apk', '.deb'],
    }
    
    def __init__(self):
        """Initialize the organizer"""
        self.folder_path = None
        self.all_files = []
        self.file_stats = defaultdict(int)
        self.duplicate_files = []
        self.organized_count = 0
        
    def print_header(self, text):
        """Print formatted header"""
        print(f"\n{Colors.HEADER}{Colors.BOLD}{'='*60}")
        print(f"{text:^60}")
        print(f"{'='*60}{Colors.ENDC}\n")
    
    def print_success(self, text):
        """Print success message"""
        print(f"{Colors.GREEN}✅ {text}{Colors.ENDC}")
    
    def print_error(self, text):
        """Print error message"""
        print(f"{Colors.RED}❌ {text}{Colors.ENDC}")
    
    def print_info(self, text):
        """Print info message"""
        print(f"{Colors.CYAN}ℹ️  {text}{Colors.ENDC}")
    
    def print_warning(self, text):
        """Print warning message"""
        print(f"{Colors.YELLOW}⚠️  {text}{Colors.ENDC}")
    
    # MODULE 1: Directory Selection
    def select_directory(self):
        """Allow user to select a directory"""
        self.print_header("MODULE 1: DIRECTORY SELECTION")
        
        while True:
            try:
                folder_path = input(f"{Colors.BLUE}Enter Folder Path:{Colors.ENDC} ").strip()
                
                # Remove quotes if user added them
                folder_path = folder_path.strip('"\'')
                
                # Verify directory exists
                if not os.path.exists(folder_path):
                    self.print_error(f"Invalid Path: '{folder_path}' does not exist!")
                    continue
                
                if not os.path.isdir(folder_path):
                    self.print_error("The path is not a directory!")
                    continue
                
                # Check if user has read/write permissions
                if not os.access(folder_path, os.R_OK):
                    self.print_error("Permission Denied: No read access to this folder!")
                    continue
                
                self.folder_path = folder_path
                self.print_success(f"Directory selected: {folder_path}")
                return True
                
            except Exception as e:
                self.print_error(f"Error: {str(e)}")
    
    # MODULE 2: File Scanning
    def scan_files(self):
        """Scan all files in the selected directory"""
        self.print_header("MODULE 2: FILE SCANNING")
        
        try:
            self.all_files = []
            
            # Scan all files (not subdirectories)
            for item in os.listdir(self.folder_path):
                item_path = os.path.join(self.folder_path, item)
                if os.path.isfile(item_path):
                    self.all_files.append(item)
            
            # Sort files for display
            self.all_files.sort()
            
            # Display results
            total_files = len(self.all_files)
            self.print_info(f"Found {Colors.BOLD}{total_files}{Colors.ENDC} Files\n")
            
            # Display file names and extensions
            print(f"{Colors.CYAN}{'-'*60}")
            print(f"{'File Name':<40} {'Extension':<15}")
            print(f"{'-'*60}{Colors.ENDC}")
            
            for filename in self.all_files:
                _, ext = os.path.splitext(filename)
                ext = ext if ext else "[No Extension]"
                print(f"{filename:<40} {ext:<15}")
            
            print(f"{Colors.CYAN}{'-'*60}{Colors.ENDC}\n")
            
            return len(self.all_files) > 0
            
        except PermissionError:
            self.print_error("Permission Denied: Cannot access folder contents!")
            return False
        except Exception as e:
            self.print_error(f"Error scanning files: {str(e)}")
            return False
    
    # MODULE 3: Automatic File Organization
    def organize_files(self):
        """Organize files into category folders"""
        self.print_header("MODULE 3: AUTOMATIC FILE ORGANIZATION")
        
        if not self.all_files:
            self.print_warning("No files to organize!")
            return
        
        try:
            self.organized_count = 0
            
            # Progress bar setup
            total = len(self.all_files)
            
            for idx, filename in enumerate(self.all_files, 1):
                # Show progress
                ProgressBar.show(idx, total, prefix="Organizing files")
                
                file_path = os.path.join(self.folder_path, filename)
                category = self._get_file_category(filename)
                category_path = os.path.join(self.folder_path, category)
                
                # Create category folder if it doesn't exist
                try:
                    if not os.path.exists(category_path):
                        os.makedirs(category_path)
                    
                    # Move file to category folder
                    destination = os.path.join(category_path, filename)
                    
                    # Handle file already exists
                    if os.path.exists(destination) and destination != file_path:
                        base, ext = os.path.splitext(filename)
                        counter = 1
                        new_filename = f"{base}_{counter}{ext}"
                        destination = os.path.join(category_path, new_filename)
                        while os.path.exists(destination):
                            counter += 1
                            new_filename = f"{base}_{counter}{ext}"
                            destination = os.path.join(category_path, new_filename)
                    
                    shutil.move(file_path, destination)
                    self.organized_count += 1
                    self.file_stats[category] += 1
                    
                except shutil.Error as e:
                    self.print_warning(f"Could not move {filename}: {str(e)}")
                except Exception as e:
                    self.print_warning(f"Error moving {filename}: {str(e)}")
            
            self.print_success(f"\n\nSuccessfully organized {self.organized_count} files!")
            
        except Exception as e:
            self.print_error(f"Error during organization: {str(e)}")
    
    def _get_file_category(self, filename):
        """Get category for a file based on extension"""
        _, ext = os.path.splitext(filename)
        ext = ext.lower()
        
        for category, extensions in self.EXTENSION_MAP.items():
            if ext in extensions:
                return category
        
        return 'Others'
    
    # MODULE 4: File Statistics
    def display_statistics(self):
        """Display file statistics"""
        self.print_header("MODULE 4: FILE STATISTICS")
        
        try:
            # Count files in each category
            stats = defaultdict(int)
            
            for category in ['Images', 'Documents', 'Videos', 'Audio', 'Archives', 'Programs', 'Others']:
                category_path = os.path.join(self.folder_path, category)
                if os.path.exists(category_path):
                    stats[category] = len([f for f in os.listdir(category_path) 
                                          if os.path.isfile(os.path.join(category_path, f))])
            
            total_files = sum(stats.values())
            
            # Display statistics table
            print(f"{Colors.CYAN}{Colors.BOLD}")
            print(f"{'Category':<20} {'Count':<15} {'Percentage':<15}")
            print(f"{'-'*50}")
            
            for category, count in sorted(stats.items()):
                percentage = (count / total_files * 100) if total_files > 0 else 0
                print(f"{category:<20} {count:<15} {percentage:>6.1f}%")
            
            print(f"{'-'*50}")
            print(f"{'Total Files':<20} {total_files:<15}")
            print(f"{Colors.ENDC}\n")
            
            return stats
            
        except Exception as e:
            self.print_error(f"Error calculating statistics: {str(e)}")
            return {}
    
    # MODULE 5: Search Functionality
    def search_files(self):
        """Search files by name or extension"""
        self.print_header("MODULE 5: SEARCH FUNCTIONALITY")
        
        print(f"{Colors.BLUE}Search Options:{Colors.ENDC}")
        print("1. Search by File Name")
        print("2. Search by Extension")
        choice = input(f"{Colors.BLUE}Enter your choice (1-2):{Colors.ENDC} ").strip()
        
        try:
            if choice == '1':
                search_name = input(f"{Colors.BLUE}Enter file name (or partial name):{Colors.ENDC} ").strip().lower()
                results = [f for f in self.all_files if search_name in f.lower()]
            elif choice == '2':
                search_ext = input(f"{Colors.BLUE}Enter extension (e.g., .pdf, .jpg):{Colors.ENDC} ").strip().lower()
                results = [f for f in self.all_files if f.lower().endswith(search_ext)]
            else:
                self.print_error("Invalid choice!")
                return
            
            # Display results
            if results:
                self.print_success(f"Found {len(results)} matching file(s):\n")
                print(f"{Colors.CYAN}{'-'*50}")
                for file in sorted(results):
                    print(f"  📄 {file}")
                print(f"{'-'*50}{Colors.ENDC}\n")
            else:
                self.print_warning("No matching files found!")
        
        except Exception as e:
            self.print_error(f"Error during search: {str(e)}")
    
    # MODULE 6: Duplicate File Detection
    def detect_duplicates(self):
        """Detect duplicate file names"""
        self.print_header("MODULE 6: DUPLICATE FILE DETECTION")
        
        try:
            # Scan all files (including organized folders)
            all_current_files = []
            
            for root, dirs, files in os.walk(self.folder_path):
                for file in files:
                    all_current_files.append(file)
            
            # Find duplicates
            file_count = defaultdict(list)
            for file in all_current_files:
                file_count[file].append(1)
            
            duplicates = {file: count for file, count in file_count.items() if len(count) > 1}
            
            # Display results
            if duplicates:
                self.print_warning(f"Found {len(duplicates)} duplicate file name(s):\n")
                print(f"{Colors.YELLOW}{'-'*50}")
                for filename, count in sorted(duplicates.items()):
                    print(f"  {filename} (appears {len(count)} times)")
                print(f"{'-'*50}{Colors.ENDC}\n")
            else:
                self.print_success("No Duplicate Files Found\n")
        
        except Exception as e:
            self.print_error(f"Error detecting duplicates: {str(e)}")
    
    # MODULE 7: Generate Report
    def generate_report(self):
        """Generate a comprehensive report"""
        self.print_header("MODULE 7: GENERATE REPORT")
        
        try:
            report_path = os.path.join(self.folder_path, 'file_report.txt')
            
            # Gather statistics
            stats = defaultdict(int)
            for category in ['Images', 'Documents', 'Videos', 'Audio', 'Archives', 'Programs', 'Others']:
                category_path = os.path.join(self.folder_path, category)
                if os.path.exists(category_path):
                    stats[category] = len([f for f in os.listdir(category_path) 
                                          if os.path.isfile(os.path.join(category_path, f))])
            
            # Generate report content
            with open(report_path, 'w', encoding='utf-8') as report:
                report.write("=" * 70 + "\n")
                report.write(f"{'SMART FILE ORGANIZER REPORT':^70}\n")
                report.write("=" * 70 + "\n\n")
                
                report.write(f"Generated Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                report.write(f"Folder Name: {os.path.basename(self.folder_path)}\n")
                report.write(f"Folder Path: {self.folder_path}\n\n")
                
                # Statistics
                report.write("-" * 70 + "\n")
                report.write("CATEGORY-WISE FILE COUNT\n")
                report.write("-" * 70 + "\n")
                
                total = sum(stats.values())
                for category in ['Images', 'Documents', 'Videos', 'Audio', 'Archives', 'Programs', 'Others']:
                    count = stats[category]
                    percentage = (count / total * 100) if total > 0 else 0
                    report.write(f"{category:<20} {count:>6} files ({percentage:>5.1f}%)\n")
                
                report.write("-" * 70 + "\n")
                report.write(f"{'TOTAL FILES':<20} {total:>6} files\n\n")
                
                # Folder structure
                report.write("-" * 70 + "\n")
                report.write("ORGANIZED FOLDER STRUCTURE\n")
                report.write("-" * 70 + "\n")
                for category in ['Images', 'Documents', 'Videos', 'Audio', 'Archives', 'Programs', 'Others']:
                    category_path = os.path.join(self.folder_path, category)
                    if os.path.exists(category_path):
                        report.write(f"└── {category}/\n")
                        files = [f for f in os.listdir(category_path) 
                                if os.path.isfile(os.path.join(category_path, f))]
                        for file in sorted(files)[:5]:  # Show first 5 files
                            report.write(f"    ├── {file}\n")
                        if len(files) > 5:
                            report.write(f"    └── ... and {len(files) - 5} more files\n")
                
                report.write("\n" + "=" * 70 + "\n")
                report.write(f"Report generated by Smart File Organizer\n")
                report.write("=" * 70 + "\n")
            
            self.print_success(f"Report generated: {report_path}")
            
            # Display report preview
            print(f"\n{Colors.CYAN}{'-'*70}")
            with open(report_path, 'r') as report:
                print(report.read())
            print(f"{'-'*70}{Colors.ENDC}\n")
            
        except Exception as e:
            self.print_error(f"Error generating report: {str(e)}")
    
    # BONUS: Export Report to CSV
    def export_report_csv(self):
        """Export statistics to CSV format"""
        self.print_header("BONUS: EXPORT REPORT TO CSV")
        
        try:
            csv_path = os.path.join(self.folder_path, 'file_report.csv')
            
            # Gather statistics
            stats = defaultdict(int)
            for category in ['Images', 'Documents', 'Videos', 'Audio', 'Archives', 'Programs', 'Others']:
                category_path = os.path.join(self.folder_path, category)
                if os.path.exists(category_path):
                    stats[category] = len([f for f in os.listdir(category_path) 
                                          if os.path.isfile(os.path.join(category_path, f))])
            
            total = sum(stats.values())
            
            # Write CSV
            with open(csv_path, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile)
                writer.writerow(['Generated', datetime.now().strftime('%Y-%m-%d %H:%M:%S')])
                writer.writerow(['Folder Path', self.folder_path])
                writer.writerow([])
                writer.writerow(['Category', 'Count', 'Percentage'])
                writer.writerow(['-'*50, '-'*50, '-'*50])
                
                for category in ['Images', 'Documents', 'Videos', 'Audio', 'Archives', 'Programs', 'Others']:
                    count = stats[category]
                    percentage = (count / total * 100) if total > 0 else 0
                    writer.writerow([category, count, f"{percentage:.1f}%"])
                
                writer.writerow(['-'*50, '-'*50, '-'*50])
                writer.writerow(['Total', total, '100%'])
            
            self.print_success(f"CSV report exported: {csv_path}")
        
        except Exception as e:
            self.print_error(f"Error exporting CSV: {str(e)}")
    
    # BONUS: Sort Files by Size
    def sort_files_by_size(self):
        """Sort and display files by size"""
        self.print_header("BONUS: SORT FILES BY SIZE")
        
        try:
            file_sizes = []
            
            for root, dirs, files in os.walk(self.folder_path):
                for file in files:
                    file_path = os.path.join(root, file)
                    try:
                        size = os.path.getsize(file_path)
                        relative_path = os.path.relpath(file_path, self.folder_path)
                        file_sizes.append((relative_path, size))
                    except:
                        pass
            
            # Sort by size (largest first)
            file_sizes.sort(key=lambda x: x[1], reverse=True)
            
            # Display
            print(f"{Colors.CYAN}{Colors.BOLD}")
            print(f"{'File Name':<45} {'Size':<15}")
            print(f"{'-'*65}")
            
            total_size = 0
            for file_path, size in file_sizes[:20]:  # Show top 20
                total_size += size
                size_str = self._format_size(size)
                print(f"{file_path:<45} {size_str:>15}")
            
            if len(file_sizes) > 20:
                print(f"... and {len(file_sizes) - 20} more files")
            
            print(f"{'-'*65}")
            print(f"{'Total Size':<45} {self._format_size(total_size):>15}")
            print(f"{Colors.ENDC}\n")
        
        except Exception as e:
            self.print_error(f"Error sorting files: {str(e)}")
    
    # BONUS: Largest File Finder
    def find_largest_files(self):
        """Find and display largest files"""
        self.print_header("BONUS: LARGEST FILE FINDER")
        
        try:
            file_sizes = []
            
            for root, dirs, files in os.walk(self.folder_path):
                for file in files:
                    file_path = os.path.join(root, file)
                    try:
                        size = os.path.getsize(file_path)
                        relative_path = os.path.relpath(file_path, self.folder_path)
                        file_sizes.append((relative_path, size))
                    except:
                        pass
            
            # Sort and get top 10
            file_sizes.sort(key=lambda x: x[1], reverse=True)
            top_files = file_sizes[:10]
            
            # Display
            self.print_info(f"Top 10 Largest Files:\n")
            print(f"{Colors.CYAN}{Colors.BOLD}")
            print(f"{'#':<5} {'File Name':<40} {'Size':<15}")
            print(f"{'-'*65}")
            
            total_size = 0
            for idx, (file_path, size) in enumerate(top_files, 1):
                total_size += size
                size_str = self._format_size(size)
                print(f"{idx:<5} {file_path:<40} {size_str:>15}")
            
            print(f"{'-'*65}")
            print(f"Combined size of top 10: {self._format_size(total_size)}")
            print(f"{Colors.ENDC}\n")
        
        except Exception as e:
            self.print_error(f"Error finding largest files: {str(e)}")
    
    # BONUS: Recently Modified Files
    def show_recently_modified(self):
        """Show recently modified files"""
        self.print_header("BONUS: RECENTLY MODIFIED FILES")
        
        try:
            modified_files = []
            
            for root, dirs, files in os.walk(self.folder_path):
                for file in files:
                    file_path = os.path.join(root, file)
                    try:
                        mod_time = os.path.getmtime(file_path)
                        relative_path = os.path.relpath(file_path, self.folder_path)
                        modified_files.append((relative_path, mod_time))
                    except:
                        pass
            
            # Sort by modification time (newest first)
            modified_files.sort(key=lambda x: x[1], reverse=True)
            
            # Display top 15
            self.print_info(f"Top 15 Recently Modified Files:\n")
            print(f"{Colors.CYAN}{Colors.BOLD}")
            print(f"{'File Name':<40} {'Modified Date':<25}")
            print(f"{'-'*70}")
            
            for file_path, mod_time in modified_files[:15]:
                mod_date = datetime.fromtimestamp(mod_time).strftime('%Y-%m-%d %H:%M:%S')
                print(f"{file_path:<40} {mod_date:<25}")
            
            print(f"{Colors.ENDC}\n")
        
        except Exception as e:
            self.print_error(f"Error finding modified files: {str(e)}")
    
    @staticmethod
    def _format_size(bytes_size):
        """Format bytes to human readable format"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if bytes_size < 1024.0:
                return f"{bytes_size:.2f} {unit}"
            bytes_size /= 1024.0
        return f"{bytes_size:.2f} TB"


def display_main_menu():
    """Display main menu"""
    print(f"\n{Colors.HEADER}{Colors.BOLD}{'='*60}")
    print(f"{'SMART FILE ORGANIZER - MAIN MENU':^60}")
    print(f"{'='*60}{Colors.ENDC}\n")
    print("1.  Select Directory")
    print("2.  Scan Files")
    print("3.  Organize Files")
    print("4.  View Statistics")
    print("5.  Search Files")
    print("6.  Detect Duplicates")
    print("7.  Generate Report")
    print("\n--- BONUS FEATURES ---")
    print("8.  Export Report to CSV")
    print("9.  Sort Files by Size")
    print("10. Find Largest Files")
    print("11. Recently Modified Files")
    print("12. Exit")
    print(f"{Colors.HEADER}{'='*60}{Colors.ENDC}")


def main():
    """Main function"""
    organizer = FileOrganizer()
    
    print(f"\n{Colors.GREEN}{Colors.BOLD}Welcome to Smart File Organizer!{Colors.ENDC}")
    print(f"{Colors.GREEN}A practical automation tool for organizing your files{Colors.ENDC}\n")
    
    while True:
        display_main_menu()
        choice = input(f"\n{Colors.BLUE}Enter your choice (1-12):{Colors.ENDC} ").strip()
        
        try:
            if choice == '1':
                organizer.select_directory()
            
            elif choice == '2':
                if not organizer.folder_path:
                    organizer.print_warning("Please select a directory first!")
                else:
                    organizer.scan_files()
            
            elif choice == '3':
                if not organizer.folder_path:
                    organizer.print_warning("Please select a directory first!")
                else:
                    confirm = input(f"{Colors.YELLOW}This will move files. Continue? (yes/no):{Colors.ENDC} ").strip().lower()
                    if confirm == 'yes':
                        organizer.organize_files()
                    else:
                        print("Organization cancelled.")
            
            elif choice == '4':
                if not organizer.folder_path:
                    organizer.print_warning("Please select a directory first!")
                else:
                    organizer.display_statistics()
            
            elif choice == '5':
                if not organizer.all_files:
                    organizer.print_warning("No files scanned. Please scan files first!")
                else:
                    organizer.search_files()
            
            elif choice == '6':
                if not organizer.folder_path:
                    organizer.print_warning("Please select a directory first!")
                else:
                    organizer.detect_duplicates()
            
            elif choice == '7':
                if not organizer.folder_path:
                    organizer.print_warning("Please select a directory first!")
                else:
                    organizer.generate_report()
            
            elif choice == '8':
                if not organizer.folder_path:
                    organizer.print_warning("Please select a directory first!")
                else:
                    organizer.export_report_csv()
            
            elif choice == '9':
                if not organizer.folder_path:
                    organizer.print_warning("Please select a directory first!")
                else:
                    organizer.sort_files_by_size()
            
            elif choice == '10':
                if not organizer.folder_path:
                    organizer.print_warning("Please select a directory first!")
                else:
                    organizer.find_largest_files()
            
            elif choice == '11':
                if not organizer.folder_path:
                    organizer.print_warning("Please select a directory first!")
                else:
                    organizer.show_recently_modified()
            
            elif choice == '12':
                print(f"\n{Colors.GREEN}{Colors.BOLD}Thank you for using Smart File Organizer!{Colors.ENDC}")
                print(f"{Colors.GREEN}Goodbye!{Colors.ENDC}\n")
                break
            
            else:
                organizer.print_error("Invalid choice! Please select a valid option.")
        
        except KeyboardInterrupt:
            print(f"\n\n{Colors.YELLOW}Program interrupted by user.{Colors.ENDC}")
            break
        except Exception as e:
            organizer.print_error(f"An unexpected error occurred: {str(e)}")


if __name__ == "__main__":
    main()