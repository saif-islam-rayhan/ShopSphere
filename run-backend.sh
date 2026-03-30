#!/bin/bash
cd /home/rayhan/Documents/Shopverse/backend
echo "Starting ShopSphere Backend..."
echo "MongoDB URL: $(grep MONGODB_URL .env | cut -d'=' -f2)"
python main.py
