#!/system/bin/sh

# Memeriksa Python
if ! command -v python >/dev/null 2>&1; then
    echo "Error: Python belum terpasang!"
    exit 1
fi

# Membuat folder tersembunyi
mkdir -p "$HOME/.jpy"

# Menyalin program
cp "$(dirname "$0")/jpy.py" "$HOME/.jpy/jpy.py"

# Membuat folder executable
mkdir -p "$PREFIX/bin"

# Membuat perintah JPy
cat > "$PREFIX/bin/jpy" <<'EOF'
#!/system/bin/sh
exec python "$HOME/.jpy/jpy.py" "$@"
EOF

# Memberikan izin
chmod +x "$PREFIX/bin/jpy"

echo ""
echo "JPy berhasil dipasang!"
echo "Lokasi: $HOME/.jpy"
echo ""
echo "Gunakan perintah:"
echo "jpy --help"
