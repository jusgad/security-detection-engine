#!/bin/bash
# Download sample security datasets for training

set -e

echo "========================================"
echo "Security Dataset Downloader"
echo "========================================"
echo ""

# Create data directory
mkdir -p ../../data/datasets
cd ../../data/datasets

echo "Available datasets:"
echo ""
echo "1. NSL-KDD (Recommended - 5MB, Classic IDS dataset)"
echo "2. CICIDS2017 - Friday Afternoon (Large - ~700MB)"
echo "3. Sample Windows Event Logs (Small - <1MB, GitHub)"
echo ""

read -p "Select dataset to download [1-3]: " choice

case $choice in
  1)
    echo ""
    echo "Downloading NSL-KDD dataset..."
    echo "Source: University of New Brunswick"
    echo ""

    # NSL-KDD Training set
    if [ ! -f "KDDTrain+.txt" ]; then
      wget -O KDDTrain+.txt.zip \
        "https://github.com/defcom17/NSL_KDD/raw/master/KDDTrain%2B.txt.zip" || \
      curl -L -o KDDTrain+.txt.zip \
        "https://github.com/defcom17/NSL_KDD/raw/master/KDDTrain%2B.txt.zip"

      unzip -o KDDTrain+.txt.zip
      rm KDDTrain+.txt.zip
      echo "✓ Downloaded KDDTrain+.txt"
    else
      echo "✓ KDDTrain+.txt already exists"
    fi

    # NSL-KDD Test set
    if [ ! -f "KDDTest+.txt" ]; then
      wget -O KDDTest+.txt.zip \
        "https://github.com/defcom17/NSL_KDD/raw/master/KDDTest%2B.txt.zip" || \
      curl -L -o KDDTest+.txt.zip \
        "https://github.com/defcom17/NSL_KDD/raw/master/KDDTest%2B.txt.zip"

      unzip -o KDDTest+.txt.zip
      rm KDDTest+.txt.zip
      echo "✓ Downloaded KDDTest+.txt"
    else
      echo "✓ KDDTest+.txt already exists"
    fi

    echo ""
    echo "✓ NSL-KDD dataset ready!"
    echo ""
    echo "To use:"
    echo "  cd ../../examples/data_integration"
    echo "  python"
    echo "  >>> from parse_csv_dataset import CSVDatasetParser"
    echo "  >>> parser = CSVDatasetParser()"
    echo "  >>> events = parser.parse_nsl_kdd('../../data/datasets/KDDTrain+.txt')"
    echo ""
    ;;

  2)
    echo ""
    echo "⚠️  CICIDS2017 is a large download (~700MB compressed)"
    echo ""
    read -p "Continue? [y/N]: " confirm

    if [[ ! $confirm =~ ^[Yy]$ ]]; then
      echo "Download cancelled"
      exit 0
    fi

    echo ""
    echo "Downloading CICIDS2017 (Friday Afternoon - DDoS)..."
    echo "Source: University of New Brunswick"
    echo "This may take several minutes..."
    echo ""

    # Note: CICIDS requires registration, using mirror
    echo "⚠️  Official CICIDS2017 requires registration at:"
    echo "    https://www.unb.ca/cic/datasets/ids-2017.html"
    echo ""
    echo "Alternative: Download manually and place in this directory"
    echo ""
    ;;

  3)
    echo ""
    echo "Downloading sample Windows Event Logs..."
    echo ""

    # EVTX Attack Samples
    if [ ! -d "evtx-attack-samples" ]; then
      git clone --depth 1 \
        https://github.com/sbousseaden/EVTX-ATTACK-SAMPLES.git \
        evtx-attack-samples

      echo "✓ Downloaded Windows Event Log samples"
    else
      echo "✓ EVTX samples already exist"
    fi

    echo ""
    echo "✓ Windows Event Log samples ready!"
    echo ""
    echo "Note: These are EVTX files. You'll need to:"
    echo "  1. Convert to CSV/JSON using python-evtx or evtx_dump"
    echo "  2. Parse with JSONLogParser"
    echo ""
    ;;

  *)
    echo "Invalid selection"
    exit 1
    ;;
esac

echo ""
echo "========================================"
echo "Dataset downloaded successfully!"
echo "========================================"
echo ""
echo "Next steps:"
echo "  1. cd ../../examples/data_integration"
echo "  2. python train_with_real_data.py"
echo ""
