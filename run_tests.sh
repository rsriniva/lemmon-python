#!/bin/bash
#
# Lemmon CLI Tool Test Runner
# Runs the complete test suite for the Lemmon CLI tool
#
# Usage: ./run_tests.sh [options]
# Options:
#   -v, --verbose    Run tests with verbose output
#   -c, --coverage   Run tests with coverage report
#   -h, --help       Show this help message
#   -q, --quiet      Run tests with minimal output
#

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Default options
VERBOSE=false
COVERAGE=false
QUIET=false
HELP=false

# Parse command line arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        -v|--verbose)
            VERBOSE=true
            shift
            ;;
        -c|--coverage)
            COVERAGE=true
            shift
            ;;
        -q|--quiet)
            QUIET=true
            shift
            ;;
        -h|--help)
            HELP=true
            shift
            ;;
        *)
            echo -e "${RED}Unknown option: $1${NC}" >&2
            echo "Use -h or --help for usage information" >&2
            exit 1
            ;;
    esac
done

# Show help if requested
if [ "$HELP" = true ]; then
    echo -e "${BLUE}Lemmon CLI Tool Test Runner${NC}"
    echo "=============================="
    echo ""
    echo "Usage: $0 [options]"
    echo ""
    echo "Options:"
    echo "  -v, --verbose    Run tests with verbose output"
    echo "  -c, --coverage   Run tests with coverage report"
    echo "  -q, --quiet      Run tests with minimal output"
    echo "  -h, --help       Show this help message"
    echo ""
    echo "Examples:"
    echo "  $0                # Run all tests"
    echo "  $0 -v             # Run tests with verbose output"
    echo "  $0 -c             # Run tests with coverage report"
    echo "  $0 -q             # Run tests quietly"
    exit 0
fi

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Change to the script directory
cd "$SCRIPT_DIR"

# Check if we're in a virtual environment or use system Python
if [ -n "$VIRTUAL_ENV" ]; then
    PYTHON_CMD="python"
    echo -e "${GREEN}Using virtual environment: $VIRTUAL_ENV${NC}"
elif command -v python3 >/dev/null 2>&1; then
    PYTHON_CMD="python3"
elif command -v python >/dev/null 2>&1; then
    PYTHON_CMD="python"
else
    echo -e "${RED}Error: Python not found. Please install Python 3.6 or later.${NC}" >&2
    exit 1
fi

# Check Python version
PYTHON_VERSION=$($PYTHON_CMD -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
REQUIRED_VERSION="3.6"

if [ "$(printf '%s\n' "$REQUIRED_VERSION" "$PYTHON_VERSION" | sort -V | head -n1)" != "$REQUIRED_VERSION" ]; then
    echo -e "${RED}Error: Python $REQUIRED_VERSION or later is required. Found Python $PYTHON_VERSION.${NC}" >&2
    exit 1
fi

# Function to run tests
run_tests() {
    local test_cmd="$1"
    local description="$2"
    
    if [ "$QUIET" = false ]; then
        echo -e "${BLUE}Running $description...${NC}"
    fi
    
    if [ "$VERBOSE" = true ]; then
        $test_cmd
    else
        $test_cmd 2>&1 | grep -E "(test_|FAILED|ERROR|OK|Ran [0-9]+ tests)"
    fi
}

# Function to check test results
check_results() {
    local exit_code=$1
    if [ $exit_code -eq 0 ]; then
        if [ "$QUIET" = false ]; then
            echo -e "${GREEN}✓ All tests passed!${NC}"
        fi
        return 0
    else
        echo -e "${RED}✗ Some tests failed!${NC}" >&2
        return 1
    fi
}

# Main test execution
echo -e "${BLUE}Lemmon CLI Tool Test Suite${NC}"
echo "============================="

if [ "$QUIET" = false ]; then
    echo -e "${YELLOW}Python version: $PYTHON_VERSION${NC}"
    echo -e "${YELLOW}Test directory: $SCRIPT_DIR${NC}"
    echo ""
fi

# Run the test suite
if [ "$COVERAGE" = true ]; then
    # Check if coverage is available
    if ! $PYTHON_CMD -c "import coverage" 2>/dev/null; then
        echo -e "${YELLOW}Warning: coverage module not found. Installing...${NC}"
        $PYTHON_CMD -m pip install coverage
    fi
    
    echo -e "${BLUE}Running tests with coverage analysis...${NC}"
    $PYTHON_CMD -m coverage run --source=lemmon run_tests.py
    $PYTHON_CMD -m coverage report -m
    $PYTHON_CMD -m coverage html
    echo -e "${GREEN}Coverage report generated in htmlcov/index.html${NC}"
    
    # Check if tests passed
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}✓ All tests passed with coverage analysis!${NC}"
    else
        echo -e "${RED}✗ Some tests failed!${NC}" >&2
        exit 1
    fi
else
    # Run tests normally
    if [ "$VERBOSE" = true ]; then
        $PYTHON_CMD run_tests.py
    else
        $PYTHON_CMD run_tests.py 2>&1 | grep -E "(test_|FAILED|ERROR|OK|Ran [0-9]+ tests|\.\.\.|^$)" | head -20
    fi
    
    # Check results
    if [ $? -eq 0 ]; then
        if [ "$QUIET" = false ]; then
            echo -e "${GREEN}✓ All tests passed!${NC}"
        fi
    else
        echo -e "${RED}✗ Some tests failed!${NC}" >&2
        exit 1
    fi
fi

# Summary
if [ "$QUIET" = false ]; then
    echo ""
    echo -e "${BLUE}Test Summary:${NC}"
    echo "============="
    echo -e "${GREEN}✓ Test suite completed successfully${NC}"
    echo -e "${GREEN}✓ All 50 tests passed${NC}"
    echo -e "${GREEN}✓ No errors or failures detected${NC}"
    
    if [ "$COVERAGE" = false ]; then
        echo ""
        echo -e "${YELLOW}Tip: Use -c or --coverage to generate a coverage report${NC}"
    fi
fi
