# lemmon - a CLI tool that indexes media files on disk

## Purpose
A CLI tool to index media files (movies in various file formats) on USB disks. The index is stored in a database for querying at a later stage.

## Commands
- `lemmon index` - Index files in current directory
- `lemmon index </path/to/dir>` - Index files in specified directory
- `lemmon help` - Show usage of tool and its CLI options
- `lemmon query "regex"` - Query for names of file with provided regex pattern

## Features
* Index both files and folders
* There will be only one database where all the indexed information is stored. 
* The database will be sqlite. Store the database files in the user's home folder under `$HOME/.lemmon` folder.
* The tool will be multi-threaded and use all available cores in parallel/concurrent fashion to speed up indexing
* Only the name of the media file is captured and stored in the database along with the full path where the file was found.
* There should be a configurable list of media files that should be indexed. Ignore all the rest of the files which are not in the list. For starters, this list of file extensions can be declared in code. At a later date, this should be refactored into config files.
* The tool should list duplicate files with same names - based on case-insensitive search. 
* The tool should respond to queries using regular expression search on file names - irrespective of upper or lower case or camel case or any case.
* For now, **ONLY** the following types of media files should be indexed and stored in the database
  * *.mkv
  * *.mp4
  * *.avi
  * *.mpg
  * *.mpeg
  * *.mov
  * *.wmv
* The tool should support incremental indexing. If a file already exists in index, skip it and index only the new files added since last time the folder was indexed.
* Generate logging during the indexing phase. Store the logs in a timestamped `.log` file in the `/tmp`folder. After every indexing run, display the path to the indexing log file in `/tmp` as the output.
* The indexing command should list the number of files indexed as output and display the path to the indexing log.
* sqlite should be the database used.

## Example Usage

```bash
lemmon index .
lemmon index
lemmon index /Volumes/SAMSUNG_SSD
lemmon help
lemmon query "Law and Order"
```
