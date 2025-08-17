#!/bin/bash

# Audiveris Setup Script
# This script downloads and sets up Audiveris for the sheet music converter

echo "Setting up Audiveris..."

# Create audiveris directory if it doesn't exist
mkdir -p /app/audiveris

# Download Audiveris
echo "Downloading Audiveris..."
wget https://github.com/Audiveris/audiveris/releases/download/v5.3.3/audiveris-5.3.3.zip

# Unzip Audiveris
echo "Extracting Audiveris..."
unzip audiveris-5.3.3.zip -d /app/audiveris

# Clean up zip file
echo "Cleaning up..."
rm audiveris-5.3.3.zip

echo "Audiveris setup complete!"
