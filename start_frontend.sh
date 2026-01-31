#!/bin/bash
# CodePilot Frontend - Get Started Script
# This file provides the exact commands to start developing

echo "=========================================="
echo "CodePilot Frontend - Quick Start"
echo "=========================================="
echo ""

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed. Please install Node.js 16+ first."
    echo "   Download from: https://nodejs.org/"
    exit 1
fi

echo "✅ Node.js version: $(node --version)"
echo "✅ npm version: $(npm --version)"
echo ""

# Navigate to frontend directory
cd "$(dirname "$0")/frontend" || exit 1

echo "📁 Working directory: $(pwd)"
echo ""

# Install dependencies if node_modules doesn't exist
if [ ! -d "node_modules" ]; then
    echo "📦 Installing dependencies... (this may take 1-2 minutes)"
    npm install
    if [ $? -ne 0 ]; then
        echo "❌ npm install failed. Please check your internet connection and try again."
        exit 1
    fi
    echo "✅ Dependencies installed successfully"
else
    echo "✅ Dependencies already installed"
fi

echo ""
echo "=========================================="
echo "🚀 Starting development server..."
echo "=========================================="
echo ""
echo "The app will be available at: http://localhost:3000"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

# Start development server
npm run dev
