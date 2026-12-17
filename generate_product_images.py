"""
Generate realistic SVG product images for WatsonMart.
Saves each image as an SVG file in static/images/products/
Run: python generate_product_images.py
"""

import os

OUTPUT_DIR = os.path.join("static", "images", "products")
os.makedirs(OUTPUT_DIR, exist_ok=True)


def save(filename, svg_content):
    path = os.path.join(OUTPUT_DIR, filename)
    with open(path, "w", encoding="utf-8") as f:
        f.write(svg_content)
    print(f"  [+] {filename}")


# ── Headphones ────────────────────────────────────────────────────────────────
save("headphones.svg", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400">
  <rect width="400" height="400" fill="#f0f4ff" rx="20"/>
  <ellipse cx="200" cy="170" rx="90" ry="80" fill="none" stroke="#3b3b6b" stroke-width="18" stroke-linecap="round"/>
  <rect x="96" y="200" width="36" height="60" rx="14" fill="#6366f1"/>
  <rect x="268" y="200" width="36" height="60" rx="14" fill="#6366f1"/>
  <rect x="100" y="224" width="28" height="36" rx="8" fill="#4f46e5"/>
  <rect x="272" y="224" width="28" height="36" rx="8" fill="#4f46e5"/>
  <circle cx="114" cy="242" r="6" fill="#a5b4fc"/>
  <circle cx="286" cy="242" r="6" fill="#a5b4fc"/>
  <path d="M110 170 Q200 100 290 170" fill="none" stroke="#1e1b4b" stroke-width="12" stroke-linecap="round"/>
  <text x="200" y="360" font-family="Poppins,sans-serif" font-size="22" font-weight="700" fill="#1e1b4b" text-anchor="middle">Wireless Headphones</text>
</svg>""")

# ── Smart TV ──────────────────────────────────────────────────────────────────
save("smart-tv.svg", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400">
  <rect width="400" height="400" fill="#f0f9ff" rx="20"/>
  <rect x="50" y="70" width="300" height="200" rx="16" fill="#1e293b"/>
  <rect x="62" y="82" width="276" height="176" rx="10" fill="#0f172a"/>
  <rect x="70" y="90" width="260" height="160" rx="6" fill="#1d4ed8"/>
  <rect x="80" y="100" width="240" height="140" rx="4" fill="#0ea5e9" opacity="0.15"/>
  <text x="200" y="175" font-family="sans-serif" font-size="36" fill="white" text-anchor="middle" font-weight="bold">4K</text>
  <text x="200" y="205" font-family="sans-serif" font-size="14" fill="#93c5fd" text-anchor="middle">SMART TV</text>
  <rect x="170" y="272" width="60" height="12" rx="6" fill="#334155"/>
  <rect x="150" y="284" width="100" height="24" rx="8" fill="#475569"/>
  <circle cx="200" cy="310" r="4" fill="#94a3b8"/>
  <text x="200" y="370" font-family="Poppins,sans-serif" font-size="20" font-weight="700" fill="#0f172a" text-anchor="middle">55″ 4K Smart TV</text>
</svg>""")

# ── Gaming Keyboard ───────────────────────────────────────────────────────────
save("keyboard.svg", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400">
  <rect width="400" height="400" fill="#0f0f1a" rx="20"/>
  <rect x="40" y="120" width="320" height="180" rx="18" fill="#1a1a2e"/>
  <rect x="50" y="130" width="300" height="160" rx="12" fill="#16213e"/>
  <!-- Key rows -->
  <g fill="#0f3460">
    <!-- Row 1 -->
    <rect x="60" y="142" width="24" height="20" rx="4"/>
    <rect x="90" y="142" width="24" height="20" rx="4" fill="#6366f1"/>
    <rect x="120" y="142" width="24" height="20" rx="4"/>
    <rect x="150" y="142" width="24" height="20" rx="4" fill="#ec4899"/>
    <rect x="180" y="142" width="24" height="20" rx="4"/>
    <rect x="210" y="142" width="24" height="20" rx="4" fill="#f59e0b"/>
    <rect x="240" y="142" width="24" height="20" rx="4"/>
    <rect x="270" y="142" width="24" height="20" rx="4" fill="#10b981"/>
    <rect x="300" y="142" width="36" height="20" rx="4"/>
    <!-- Row 2 -->
    <rect x="60" y="170" width="28" height="20" rx="4"/>
    <rect x="95" y="170" width="24" height="20" rx="4" fill="#6366f1"/>
    <rect x="125" y="170" width="24" height="20" rx="4" fill="#8b5cf6"/>
    <rect x="155" y="170" width="24" height="20" rx="4"/>
    <rect x="185" y="170" width="24" height="20" rx="4" fill="#06b6d4"/>
    <rect x="215" y="170" width="24" height="20" rx="4"/>
    <rect x="245" y="170" width="24" height="20" rx="4" fill="#f43f5e"/>
    <rect x="275" y="170" width="24" height="20" rx="4"/>
    <rect x="305" y="170" width="31" height="20" rx="4"/>
    <!-- Row 3 -->
    <rect x="60" y="198" width="32" height="20" rx="4"/>
    <rect x="99" y="198" width="24" height="20" rx="4" fill="#a78bfa"/>
    <rect x="129" y="198" width="24" height="20" rx="4"/>
    <rect x="159" y="198" width="24" height="20" rx="4" fill="#34d399"/>
    <rect x="189" y="198" width="24" height="20" rx="4"/>
    <rect x="219" y="198" width="24" height="20" rx="4"/>
    <rect x="249" y="198" width="24" height="20" rx="4" fill="#fb923c"/>
    <rect x="279" y="198" width="57" height="20" rx="4"/>
    <!-- Row 4 - Spacebar -->
    <rect x="60" y="226" width="44" height="20" rx="4"/>
    <rect x="110" y="226" width="32" height="20" rx="4"/>
    <rect x="148" y="226" width="104" height="20" rx="4" fill="#1e3a5f"/>
    <rect x="258" y="226" width="32" height="20" rx="4"/>
    <rect x="296" y="226" width="44" height="20" rx="4"/>
  </g>
  <text x="200" y="370" font-family="Poppins,sans-serif" font-size="20" font-weight="700" fill="#e2e8f0" text-anchor="middle">RGB Gaming Keyboard</text>
</svg>""")

# ── T-Shirt ────────────────────────────────────────────────────────────────────
save("shirt.svg", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400">
  <rect width="400" height="400" fill="#fef3c7" rx="20"/>
  <path d="M130 80 L80 140 L120 160 L110 300 L290 300 L280 160 L320 140 L270 80 L230 110 Q200 130 170 110 Z" fill="#6366f1"/>
  <path d="M130 80 L80 140 L120 160 L110 300" fill="none" stroke="#4f46e5" stroke-width="2"/>
  <path d="M270 80 L320 140 L280 160 L290 300" fill="none" stroke="#4f46e5" stroke-width="2"/>
  <path d="M150 85 Q200 120 250 85" fill="none" stroke="#a5b4fc" stroke-width="3" stroke-dasharray="4,3"/>
  <circle cx="200" cy="165" r="6" fill="#a5b4fc"/>
  <circle cx="200" cy="185" r="6" fill="#a5b4fc"/>
  <circle cx="200" cy="205" r="6" fill="#a5b4fc"/>
  <text x="200" y="360" font-family="Poppins,sans-serif" font-size="22" font-weight="700" fill="#1e1b4b" text-anchor="middle">Premium Cotton T-Shirt</text>
</svg>""")

# ── Chelsea Boots ──────────────────────────────────────────────────────────────
save("boots.svg", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400">
  <rect width="400" height="400" fill="#fdf4e7" rx="20"/>
  <path d="M80 280 Q80 180 110 150 L130 120 Q145 105 165 110 L175 180 Q190 160 230 155 L310 160 L320 180 L310 200 Q340 210 340 240 L340 265 Q340 290 310 295 L90 295 Q75 295 80 280 Z" fill="#92400e"/>
  <path d="M80 280 Q80 180 110 150 L130 120 Q145 105 165 110 L175 180" fill="none" stroke="#78350f" stroke-width="3"/>
  <path d="M165 110 Q170 108 175 110" fill="none" stroke="#78350f" stroke-width="4"/>
  <ellipse cx="200" cy="290" rx="120" ry="10" fill="#451a03" opacity="0.3"/>
  <rect x="80" y="280" width="260" height="16" rx="4" fill="#1c1917"/>
  <path d="M310 160 Q315 155 320 155 L330 160" fill="none" stroke="#78350f" stroke-width="2"/>
  <text x="200" y="365" font-family="Poppins,sans-serif" font-size="20" font-weight="700" fill="#451a03" text-anchor="middle">Leather Chelsea Boots</text>
</svg>""")

# ── Office Chair ───────────────────────────────────────────────────────────────
save("chair.svg", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400">
  <rect width="400" height="400" fill="#f0fdf4" rx="20"/>
  <rect x="135" y="70" width="130" height="160" rx="20" fill="#374151"/>
  <rect x="143" y="78" width="114" height="144" rx="14" fill="#1f2937"/>
  <!-- Mesh pattern -->
  <g stroke="#374151" stroke-width="1.5" opacity="0.6">
    <line x1="143" y1="100" x2="257" y2="100"/>
    <line x1="143" y1="120" x2="257" y2="120"/>
    <line x1="143" y1="140" x2="257" y2="140"/>
    <line x1="143" y1="160" x2="257" y2="160"/>
    <line x1="143" y1="180" x2="257" y2="180"/>
    <line x1="163" y1="78" x2="163" y2="222"/>
    <line x1="183" y1="78" x2="183" y2="222"/>
    <line x1="203" y1="78" x2="203" y2="222"/>
    <line x1="223" y1="78" x2="223" y2="222"/>
    <line x1="243" y1="78" x2="243" y2="222"/>
  </g>
  <!-- Seat -->
  <rect x="120" y="220" width="160" height="40" rx="12" fill="#4b5563"/>
  <rect x="128" y="228" width="144" height="24" rx="8" fill="#374151"/>
  <!-- Armrests -->
  <rect x="88" y="218" width="32" height="12" rx="6" fill="#374151"/>
  <rect x="94" y="230" width="20" height="40" rx="6" fill="#374151"/>
  <rect x="280" y="218" width="32" height="12" rx="6" fill="#374151"/>
  <rect x="286" y="230" width="20" height="40" rx="6" fill="#374151"/>
  <!-- Pole -->
  <rect x="188" y="260" width="24" height="50" rx="6" fill="#6b7280"/>
  <!-- Base -->
  <ellipse cx="200" cy="318" rx="80" ry="12" fill="#374151"/>
  <line x1="200" y1="318" x2="140" y2="340" stroke="#374151" stroke-width="8" stroke-linecap="round"/>
  <line x1="200" y1="318" x2="260" y2="340" stroke="#374151" stroke-width="8" stroke-linecap="round"/>
  <line x1="200" y1="318" x2="200" y2="345" stroke="#374151" stroke-width="8" stroke-linecap="round"/>
  <circle cx="140" cy="340" r="6" fill="#1f2937"/>
  <circle cx="260" cy="340" r="6" fill="#1f2937"/>
  <circle cx="200" cy="345" r="6" fill="#1f2937"/>
  <text x="200" y="390" font-family="Poppins,sans-serif" font-size="18" font-weight="700" fill="#14532d" text-anchor="middle">Ergonomic Office Chair</text>
</svg>""")

# ── Air Purifier ───────────────────────────────────────────────────────────────
save("air-purifier.svg", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400">
  <rect width="400" height="400" fill="#ecfeff" rx="20"/>
  <rect x="140" y="60" width="120" height="260" rx="24" fill="#e2e8f0"/>
  <rect x="148" y="68" width="104" height="244" rx="18" fill="#f8fafc"/>
  <!-- Vent slits -->
  <g fill="#cbd5e1">
    <rect x="160" y="90" width="80" height="6" rx="3"/>
    <rect x="160" y="104" width="80" height="6" rx="3"/>
    <rect x="160" y="118" width="80" height="6" rx="3"/>
    <rect x="160" y="132" width="80" height="6" rx="3"/>
    <rect x="160" y="146" width="80" height="6" rx="3"/>
  </g>
  <!-- Display circle -->
  <circle cx="200" cy="210" r="38" fill="#0ea5e9" opacity="0.15"/>
  <circle cx="200" cy="210" r="30" fill="#0ea5e9" opacity="0.25"/>
  <circle cx="200" cy="210" r="20" fill="#0ea5e9"/>
  <text x="200" y="215" font-family="sans-serif" font-size="10" fill="white" text-anchor="middle" font-weight="bold">AUTO</text>
  <!-- Indicator dots -->
  <circle cx="176" cy="270" r="5" fill="#22c55e"/>
  <circle cx="192" cy="270" r="5" fill="#22c55e"/>
  <circle cx="208" cy="270" r="5" fill="#f59e0b"/>
  <circle cx="224" cy="270" r="5" fill="#e5e7eb"/>
  <!-- Air waves -->
  <path d="M100 180 Q115 170 100 160" fill="none" stroke="#0ea5e9" stroke-width="3" stroke-linecap="round" opacity="0.5"/>
  <path d="M88 190 Q108 175 88 158" fill="none" stroke="#0ea5e9" stroke-width="3" stroke-linecap="round" opacity="0.35"/>
  <path d="M300 180 Q285 170 300 160" fill="none" stroke="#0ea5e9" stroke-width="3" stroke-linecap="round" opacity="0.5"/>
  <path d="M312 190 Q292 175 312 158" fill="none" stroke="#0ea5e9" stroke-width="3" stroke-linecap="round" opacity="0.35"/>
  <text x="200" y="370" font-family="Poppins,sans-serif" font-size="20" font-weight="700" fill="#0c4a6e" text-anchor="middle">Smart Air Purifier</text>
</svg>""")

# ── Running Shoes ──────────────────────────────────────────────────────────────
save("running-shoes.svg", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400">
  <rect width="400" height="400" fill="#fff7ed" rx="20"/>
  <path d="M60 250 Q65 200 100 185 L140 170 L170 160 Q200 150 230 155 L300 165 L340 175 L345 210 Q345 240 320 248 L70 258 Q58 258 60 250 Z" fill="#f97316"/>
  <path d="M60 250 Q65 200 100 185 L140 170 L170 160" fill="none" stroke="#ea580c" stroke-width="3"/>
  <path d="M140 170 L145 200 L170 195 L165 165" fill="#fed7aa"/>
  <path d="M175 162 L180 192 L205 188 L200 158" fill="#fed7aa"/>
  <path d="M210 158 L215 188 L240 185 L235 156" fill="#fed7aa"/>
  <path d="M240 158 L245 186 L270 184" fill="#fed7aa"/>
  <path d="M60 252 L345 245 L345 260 Q320 268 70 266 Z" fill="#1c1917"/>
  <path d="M80 230 Q120 215 200 218 Q270 220 330 228" fill="none" stroke="#fdba74" stroke-width="4" stroke-linecap="round" opacity="0.7"/>
  <text x="200" y="365" font-family="Poppins,sans-serif" font-size="20" font-weight="700" fill="#7c2d12" text-anchor="middle">Pro Running Shoes</text>
</svg>""")

# ── Book ───────────────────────────────────────────────────────────────────────
save("book.svg", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400">
  <rect width="400" height="400" fill="#fefce8" rx="20"/>
  <!-- Book body -->
  <rect x="100" y="70" width="200" height="270" rx="8" fill="#1e3a5f"/>
  <!-- Spine -->
  <rect x="100" y="70" width="28" height="270" rx="8" fill="#1e40af"/>
  <!-- Pages -->
  <rect x="128" y="70" width="172" height="270" rx="4" fill="#f8fafc"/>
  <rect x="128" y="70" width="172" height="270" rx="4" fill="none" stroke="#e2e8f0" stroke-width="1"/>
  <!-- Content lines -->
  <g fill="#cbd5e1">
    <rect x="148" y="110" width="132" height="8" rx="4"/>
    <rect x="148" y="128" width="120" height="6" rx="3"/>
    <rect x="148" y="144" width="132" height="6" rx="3"/>
    <rect x="148" y="160" width="108" height="6" rx="3"/>
    <rect x="148" y="185" width="132" height="6" rx="3"/>
    <rect x="148" y="201" width="124" height="6" rx="3"/>
    <rect x="148" y="217" width="132" height="6" rx="3"/>
    <rect x="148" y="233" width="96" height="6" rx="3"/>
    <rect x="148" y="258" width="132" height="6" rx="3"/>
    <rect x="148" y="274" width="114" height="6" rx="3"/>
  </g>
  <!-- Title on cover background bar -->
  <rect x="128" y="86" width="172" height="18" rx="4" fill="#1d4ed8" opacity="0.15"/>
  <text x="214" y="98" font-family="sans-serif" font-size="9" fill="#1e3a5f" text-anchor="middle" font-weight="bold">CLEAN CODE</text>
  <!-- Author label -->
  <rect x="148" y="300" width="132" height="22" rx="4" fill="#dbeafe"/>
  <text x="214" y="315" font-family="sans-serif" font-size="9" fill="#1e3a5f" text-anchor="middle">Robert C. Martin</text>
  <text x="200" y="375" font-family="Poppins,sans-serif" font-size="20" font-weight="700" fill="#1e3a5f" text-anchor="middle">Clean Code Handbook</text>
</svg>""")

# ── Vitamin C Serum ────────────────────────────────────────────────────────────
save("serum.svg", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400">
  <rect width="400" height="400" fill="#fff1f2" rx="20"/>
  <!-- Bottle body -->
  <rect x="160" y="130" width="80" height="170" rx="16" fill="#fde68a"/>
  <rect x="160" y="130" width="80" height="170" rx="16" fill="none" stroke="#f59e0b" stroke-width="2"/>
  <!-- Label -->
  <rect x="165" y="165" width="70" height="100" rx="8" fill="white" opacity="0.9"/>
  <text x="200" y="195" font-family="sans-serif" font-size="9" fill="#f59e0b" text-anchor="middle" font-weight="bold">VITAMIN C</text>
  <text x="200" y="209" font-family="sans-serif" font-size="14" fill="#1e1b4b" text-anchor="middle" font-weight="900">20%</text>
  <text x="200" y="225" font-family="sans-serif" font-size="7" fill="#6b7280" text-anchor="middle">BRIGHTENING</text>
  <text x="200" y="237" font-family="sans-serif" font-size="7" fill="#6b7280" text-anchor="middle">SERUM</text>
  <text x="200" y="255" font-family="sans-serif" font-size="8" fill="#9ca3af" text-anchor="middle">30 ml</text>
  <!-- Dropper top -->
  <rect x="186" y="100" width="28" height="32" rx="6" fill="#f59e0b"/>
  <rect x="193" y="80" width="14" height="22" rx="5" fill="#fbbf24"/>
  <ellipse cx="200" cy="80" rx="7" ry="5" fill="#fcd34d"/>
  <!-- Highlight -->
  <rect x="228" y="140" width="6" height="80" rx="3" fill="white" opacity="0.4"/>
  <text x="200" y="370" font-family="Poppins,sans-serif" font-size="18" font-weight="700" fill="#831843" text-anchor="middle">Vitamin C Serum</text>
</svg>""")

# ── STEM Robot Kit ─────────────────────────────────────────────────────────────
save("robot-kit.svg", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400">
  <rect width="400" height="400" fill="#f0f9ff" rx="20"/>
  <!-- Body -->
  <rect x="140" y="160" width="120" height="110" rx="14" fill="#3b82f6"/>
  <rect x="148" y="168" width="104" height="94" rx="10" fill="#2563eb"/>
  <!-- Chest panel -->
  <rect x="160" y="180" width="80" height="50" rx="6" fill="#1d4ed8"/>
  <circle cx="180" cy="200" r="8" fill="#22c55e"/>
  <circle cx="200" cy="200" r="8" fill="#f59e0b"/>
  <circle cx="220" cy="200" r="8" fill="#ef4444"/>
  <rect x="168" y="218" width="64" height="6" rx="3" fill="#3b82f6"/>
  <!-- Head -->
  <rect x="155" y="100" width="90" height="65" rx="14" fill="#60a5fa"/>
  <rect x="163" y="108" width="74" height="49" rx="10" fill="#3b82f6"/>
  <!-- Eyes -->
  <rect x="172" y="118" width="22" height="16" rx="5" fill="white"/>
  <rect x="206" y="118" width="22" height="16" rx="5" fill="white"/>
  <circle cx="183" cy="126" r="5" fill="#1e3a8a"/>
  <circle cx="217" cy="126" r="5" fill="#1e3a8a"/>
  <circle cx="185" cy="124" r="2" fill="white"/>
  <circle cx="219" cy="124" r="2" fill="white"/>
  <!-- Antenna -->
  <line x1="200" y1="100" x2="200" y2="78" stroke="#60a5fa" stroke-width="4" stroke-linecap="round"/>
  <circle cx="200" cy="74" r="7" fill="#f59e0b"/>
  <!-- Arms -->
  <rect x="88" y="168" width="52" height="22" rx="10" fill="#3b82f6"/>
  <rect x="260" y="168" width="52" height="22" rx="10" fill="#3b82f6"/>
  <circle cx="88" cy="179" r="12" fill="#60a5fa"/>
  <circle cx="312" cy="179" r="12" fill="#60a5fa"/>
  <!-- Legs -->
  <rect x="155" y="268" width="34" height="52" rx="10" fill="#3b82f6"/>
  <rect x="211" y="268" width="34" height="52" rx="10" fill="#3b82f6"/>
  <rect x="153" y="308" width="38" height="16" rx="8" fill="#1d4ed8"/>
  <rect x="209" y="308" width="38" height="16" rx="8" fill="#1d4ed8"/>
  <text x="200" y="375" font-family="Poppins,sans-serif" font-size="18" font-weight="700" fill="#1e3a8a" text-anchor="middle">STEM Robot Builder Kit</text>
</svg>""")

# ── Green Tea ──────────────────────────────────────────────────────────────────
save("green-tea.svg", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400">
  <rect width="400" height="400" fill="#f0fdf4" rx="20"/>
  <!-- Box -->
  <rect x="110" y="90" width="180" height="220" rx="12" fill="#166534"/>
  <rect x="118" y="98" width="164" height="204" rx="8" fill="#15803d"/>
  <!-- Label area -->
  <rect x="126" y="120" width="148" height="150" rx="6" fill="#dcfce7"/>
  <!-- Tea leaves deco -->
  <ellipse cx="200" cy="165" rx="25" ry="12" fill="#16a34a" transform="rotate(-30 200 165)"/>
  <ellipse cx="200" cy="165" rx="25" ry="12" fill="#22c55e" transform="rotate(30 200 165)"/>
  <ellipse cx="200" cy="155" rx="18" ry="9" fill="#4ade80" transform="rotate(0 200 155)"/>
  <!-- Label text -->
  <text x="200" y="208" font-family="sans-serif" font-size="11" fill="#14532d" text-anchor="middle" font-weight="bold">ORGANIC</text>
  <text x="200" y="222" font-family="sans-serif" font-size="16" fill="#166534" text-anchor="middle" font-weight="900">GREEN TEA</text>
  <text x="200" y="238" font-family="sans-serif" font-size="9" fill="#4b7c59" text-anchor="middle">100 Tea Bags</text>
  <text x="200" y="254" font-family="sans-serif" font-size="8" fill="#6b7280" text-anchor="middle">USDA CERTIFIED ORGANIC</text>
  <!-- USDA badge -->
  <circle cx="200" cy="276" r="14" fill="#166534"/>
  <text x="200" y="279" font-family="sans-serif" font-size="7" fill="white" text-anchor="middle" font-weight="bold">USDA</text>
  <!-- Steam from top -->
  <path d="M175 90 Q168 70 175 55" fill="none" stroke="#86efac" stroke-width="3" stroke-linecap="round" opacity="0.6"/>
  <path d="M200 88 Q193 68 200 53" fill="none" stroke="#86efac" stroke-width="3" stroke-linecap="round" opacity="0.6"/>
  <path d="M225 90 Q218 70 225 55" fill="none" stroke="#86efac" stroke-width="3" stroke-linecap="round" opacity="0.6"/>
  <text x="200" y="370" font-family="Poppins,sans-serif" font-size="18" font-weight="700" fill="#14532d" text-anchor="middle">Organic Green Tea</text>
</svg>""")

# ── Laptop ─────────────────────────────────────────────────────────────────────
save("laptop.svg", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400">
  <rect width="400" height="400" fill="#f8fafc" rx="20"/>
  <!-- Screen -->
  <rect x="70" y="70" width="260" height="180" rx="10" fill="#1e293b"/>
  <rect x="78" y="78" width="244" height="164" rx="6" fill="#0f172a"/>
  <!-- Screen content -->
  <rect x="86" y="86" width="228" height="148" rx="4" fill="#1a1a2e"/>
  <rect x="96" y="96" width="80" height="10" rx="3" fill="#6366f1"/>
  <rect x="96" y="114" width="120" height="6" rx="3" fill="#334155"/>
  <rect x="96" y="128" width="100" height="6" rx="3" fill="#334155"/>
  <rect x="96" y="142" width="140" height="6" rx="3" fill="#334155"/>
  <rect x="96" y="156" width="90" height="6" rx="3" fill="#334155"/>
  <rect x="214" y="96" width="96" height="70" rx="6" fill="#312e81"/>
  <rect x="220" y="102" width="84" height="58" rx="4" fill="#4338ca"/>
  <rect x="96" y="178" width="208" height="44" rx="6" fill="#1e3a5f"/>
  <!-- Hinge -->
  <rect x="70" y="248" width="260" height="6" rx="3" fill="#334155"/>
  <!-- Base -->
  <rect x="50" y="252" width="300" height="26" rx="8" fill="#1e293b"/>
  <rect x="58" y="258" width="284" height="14" rx="4" fill="#334155"/>
  <!-- Trackpad -->
  <rect x="162" y="262" width="76" height="10" rx="4" fill="#475569"/>
  <text x="200" y="320" font-family="Poppins,sans-serif" font-size="20" font-weight="700" fill="#0f172a" text-anchor="middle">Pro Laptop</text>
</svg>""")

# ── Smartphone ─────────────────────────────────────────────────────────────────
save("smartphone.svg", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400">
  <rect width="400" height="400" fill="#f0f4ff" rx="20"/>
  <rect x="135" y="50" width="130" height="280" rx="24" fill="#1e293b"/>
  <rect x="141" y="56" width="118" height="268" rx="20" fill="#0f172a"/>
  <rect x="147" y="72" width="106" height="236" rx="12" fill="#1a1a2e"/>
  <!-- Screen content -->
  <rect x="155" y="82" width="90" height="16" rx="6" fill="#6366f1"/>
  <rect x="155" y="106" width="90" height="60" rx="8" fill="#312e81"/>
  <circle cx="200" cy="136" r="20" fill="#6366f1" opacity="0.4"/>
  <circle cx="200" cy="136" r="12" fill="#818cf8"/>
  <rect x="155" y="175" width="42" height="42" rx="8" fill="#0ea5e9" opacity="0.6"/>
  <rect x="203" y="175" width="42" height="42" rx="8" fill="#10b981" opacity="0.6"/>
  <rect x="155" y="224" width="42" height="42" rx="8" fill="#f59e0b" opacity="0.6"/>
  <rect x="203" y="224" width="42" height="42" rx="8" fill="#ef4444" opacity="0.6"/>
  <!-- Notch -->
  <rect x="176" y="58" width="48" height="12" rx="6" fill="#0f172a"/>
  <circle cx="218" cy="64" r="4" fill="#1e293b"/>
  <!-- Home indicator -->
  <rect x="180" y="296" width="40" height="5" rx="3" fill="#334155"/>
  <!-- Buttons -->
  <rect x="133" y="120" width="4" height="30" rx="2" fill="#334155"/>
  <rect x="133" y="158" width="4" height="20" rx="2" fill="#334155"/>
  <rect x="263" y="128" width="4" height="40" rx="2" fill="#334155"/>
  <text x="200" y="370" font-family="Poppins,sans-serif" font-size="20" font-weight="700" fill="#1e1b4b" text-anchor="middle">Smartphone</text>
</svg>""")

# ── Smartwatch ─────────────────────────────────────────────────────────────────
save("smartwatch.svg", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400">
  <rect width="400" height="400" fill="#fdf4ff" rx="20"/>
  <!-- Strap top -->
  <rect x="165" y="55" width="70" height="80" rx="12" fill="#4f46e5"/>
  <!-- Strap bottom -->
  <rect x="165" y="265" width="70" height="80" rx="12" fill="#4f46e5"/>
  <!-- Watch body -->
  <rect x="130" y="125" width="140" height="150" rx="28" fill="#1e1b4b"/>
  <rect x="136" y="131" width="128" height="138" rx="24" fill="#0f172a"/>
  <!-- Screen -->
  <rect x="142" y="137" width="116" height="126" rx="20" fill="#1a1a2e"/>
  <!-- Watch face content -->
  <circle cx="200" cy="200" r="48" fill="none" stroke="#4f46e5" stroke-width="2" opacity="0.4"/>
  <text x="200" y="182" font-family="sans-serif" font-size="11" fill="#94a3b8" text-anchor="middle">MON 14</text>
  <text x="200" y="208" font-family="sans-serif" font-size="28" fill="white" text-anchor="middle" font-weight="bold">10:24</text>
  <text x="200" y="224" font-family="sans-serif" font-size="9" fill="#6366f1" text-anchor="middle">♥ 72 BPM</text>
  <!-- Activity ring -->
  <circle cx="200" cy="200" r="44" fill="none" stroke="#22c55e" stroke-width="4" stroke-dasharray="180 96" stroke-linecap="round" transform="rotate(-90 200 200)"/>
  <!-- Crown button -->
  <rect x="268" y="184" width="10" height="32" rx="5" fill="#334155"/>
  <text x="200" y="370" font-family="Poppins,sans-serif" font-size="20" font-weight="700" fill="#4a044e" text-anchor="middle">Smart Watch</text>
</svg>""")

# ── Dress ──────────────────────────────────────────────────────────────────────
save("dress.svg", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400">
  <rect width="400" height="400" fill="#fdf2f8" rx="20"/>
  <path d="M145 65 L120 130 L90 135 L110 155 L100 300 L300 300 L290 155 L310 135 L280 130 L255 65 Q235 85 200 87 Q165 85 145 65 Z" fill="#ec4899"/>
  <path d="M145 65 L120 130 L90 135 L110 155" fill="none" stroke="#db2777" stroke-width="2"/>
  <path d="M255 65 L280 130 L310 135 L290 155" fill="none" stroke="#db2777" stroke-width="2"/>
  <!-- Waist seam -->
  <path d="M108 195 Q200 185 292 195" fill="none" stroke="#f9a8d4" stroke-width="3" stroke-dasharray="6,4"/>
  <!-- Neckline -->
  <path d="M155 70 Q200 100 245 70" fill="none" stroke="#f9a8d4" stroke-width="3"/>
  <!-- Floral pattern dots -->
  <circle cx="160" cy="230" r="6" fill="#fce7f3" opacity="0.7"/>
  <circle cx="185" cy="255" r="5" fill="#fce7f3" opacity="0.7"/>
  <circle cx="215" cy="235" r="7" fill="#fce7f3" opacity="0.7"/>
  <circle cx="240" cy="260" r="5" fill="#fce7f3" opacity="0.7"/>
  <circle cx="170" cy="270" r="4" fill="#fce7f3" opacity="0.7"/>
  <circle cx="230" cy="275" r="6" fill="#fce7f3" opacity="0.7"/>
  <text x="200" y="365" font-family="Poppins,sans-serif" font-size="22" font-weight="700" fill="#831843" text-anchor="middle">Floral Summer Dress</text>
</svg>""")

# ── Handbag ────────────────────────────────────────────────────────────────────
save("handbag.svg", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400">
  <rect width="400" height="400" fill="#fef9ee" rx="20"/>
  <!-- Handle -->
  <path d="M155 130 Q155 75 200 75 Q245 75 245 130" fill="none" stroke="#92400e" stroke-width="14" stroke-linecap="round"/>
  <!-- Bag body -->
  <rect x="90" y="130" width="220" height="170" rx="20" fill="#b45309"/>
  <rect x="98" y="138" width="204" height="154" rx="16" fill="#d97706"/>
  <!-- Flap -->
  <path d="M98 138 Q200 110 302 138 L302 210 Q200 230 98 210 Z" fill="#b45309"/>
  <!-- Clasp -->
  <rect x="183" y="198" width="34" height="22" rx="8" fill="#fbbf24"/>
  <rect x="189" y="204" width="22" height="10" rx="4" fill="#f59e0b"/>
  <circle cx="200" cy="209" r="4" fill="#92400e"/>
  <!-- Stitching detail -->
  <rect x="106" y="146" width="188" height="156" rx="12" fill="none" stroke="#f59e0b" stroke-width="2" stroke-dasharray="6,4"/>
  <!-- Side pocket -->
  <rect x="290" y="165" width="12" height="80" rx="6" fill="#92400e"/>
  <text x="200" y="370" font-family="Poppins,sans-serif" font-size="20" font-weight="700" fill="#451a03" text-anchor="middle">Leather Handbag</text>
</svg>""")

# ── Coffee Maker ───────────────────────────────────────────────────────────────
save("coffee-maker.svg", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400">
  <rect width="400" height="400" fill="#fefce8" rx="20"/>
  <!-- Machine body -->
  <rect x="100" y="80" width="200" height="240" rx="20" fill="#292524"/>
  <rect x="108" y="88" width="184" height="224" rx="16" fill="#1c1917"/>
  <!-- Water tank -->
  <rect x="240" y="96" width="44" height="120" rx="10" fill="#44403c"/>
  <rect x="244" y="100" width="36" height="112" rx="8" fill="#57534e"/>
  <rect x="248" y="108" width="28" height="20" rx="4" fill="#78716c" opacity="0.5"/>
  <!-- Display panel -->
  <rect x="120" y="100" width="110" height="70" rx="10" fill="#0f172a"/>
  <rect x="126" y="106" width="98" height="58" rx="8" fill="#1a1a2e"/>
  <text x="175" y="130" font-family="sans-serif" font-size="10" fill="#6366f1" text-anchor="middle">BREWING</text>
  <text x="175" y="148" font-family="sans-serif" font-size="20" fill="white" text-anchor="middle" font-weight="bold">08:24</text>
  <!-- Buttons -->
  <circle cx="136" cy="192" r="12" fill="#6366f1"/>
  <circle cx="168" cy="192" r="12" fill="#374151"/>
  <circle cx="200" cy="192" r="12" fill="#374151"/>
  <circle cx="136" cy="192" r="6" fill="#818cf8"/>
  <!-- Coffee output -->
  <rect x="158" y="216" width="84" height="10" rx="4" fill="#44403c"/>
  <rect x="178" y="224" width="44" height="8" rx="3" fill="#57534e"/>
  <!-- Carafe -->
  <path d="M155 240 L155 310 Q155 325 175 325 L225 325 Q245 325 245 310 L245 240 Z" fill="#374151"/>
  <path d="M160 245 L160 308 Q160 318 178 318 L222 318 Q240 318 240 308 L240 245 Z" fill="#4b5563"/>
  <!-- Coffee level -->
  <rect x="163" y="285" width="74" height="30" rx="4" fill="#92400e" opacity="0.8"/>
  <!-- Handle -->
  <path d="M245 258 Q275 258 275 285 Q275 312 245 312" fill="none" stroke="#374151" stroke-width="14" stroke-linecap="round"/>
  <text x="200" y="380" font-family="Poppins,sans-serif" font-size="18" font-weight="700" fill="#292524" text-anchor="middle">Coffee Maker</text>
</svg>""")

# ── Blender ────────────────────────────────────────────────────────────────────
save("blender.svg", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400">
  <rect width="400" height="400" fill="#f0fdfa" rx="20"/>
  <!-- Base -->
  <rect x="135" y="290" width="130" height="50" rx="14" fill="#0f766e"/>
  <rect x="143" y="298" width="114" height="34" rx="10" fill="#0d9488"/>
  <!-- Control buttons -->
  <circle cx="172" cy="315" r="9" fill="#115e59"/>
  <circle cx="200" cy="315" r="9" fill="#14b8a6"/>
  <circle cx="228" cy="315" r="9" fill="#115e59"/>
  <circle cx="200" cy="315" r="5" fill="#5eead4"/>
  <!-- Pole -->
  <rect x="190" y="264" width="20" height="30" rx="6" fill="#134e4a"/>
  <!-- Jar -->
  <path d="M155 95 L145 265 L255 265 L245 95 Z" fill="#ccfbf1" opacity="0.9"/>
  <path d="M155 95 L145 265 L255 265 L245 95 Z" fill="none" stroke="#2dd4bf" stroke-width="3"/>
  <!-- Liquid -->
  <path d="M148 200 L152 265 L248 265 L252 200 Z" fill="#10b981" opacity="0.7"/>
  <!-- Fruits in liquid -->
  <circle cx="185" cy="240" r="12" fill="#f97316" opacity="0.8"/>
  <circle cx="210" cy="230" r="9" fill="#84cc16" opacity="0.8"/>
  <circle cx="225" cy="248" r="7" fill="#ef4444" opacity="0.8"/>
  <!-- Lid -->
  <rect x="165" y="82" width="70" height="18" rx="8" fill="#0f766e"/>
  <rect x="190" y="68" width="20" height="18" rx="6" fill="#0d9488"/>
  <!-- Shine -->
  <rect x="235" y="105" width="8" height="140" rx="4" fill="white" opacity="0.3"/>
  <text x="200" y="375" font-family="Poppins,sans-serif" font-size="20" font-weight="700" fill="#134e4a" text-anchor="middle">Power Blender</text>
</svg>""")

# ── Cookware ───────────────────────────────────────────────────────────────────
save("cookware.svg", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400">
  <rect width="400" height="400" fill="#fff7ed" rx="20"/>
  <!-- Large pot -->
  <ellipse cx="200" cy="270" rx="120" ry="18" fill="#78350f" opacity="0.3"/>
  <path d="M80 160 Q80 290 200 290 Q320 290 320 160 Z" fill="#c2410c"/>
  <path d="M80 160 L320 160" fill="none"/>
  <ellipse cx="200" cy="160" rx="120" ry="22" fill="#dc2626"/>
  <!-- Lid -->
  <ellipse cx="200" cy="145" rx="118" ry="20" fill="#b91c1c"/>
  <ellipse cx="200" cy="142" rx="100" ry="16" fill="#dc2626"/>
  <rect x="183" y="118" width="34" height="28" rx="10" fill="#7f1d1d"/>
  <ellipse cx="200" cy="118" rx="17" ry="8" fill="#991b1b"/>
  <!-- Handles -->
  <path d="M80 180 Q50 180 50 200 Q50 220 80 220" fill="none" stroke="#7f1d1d" stroke-width="16" stroke-linecap="round"/>
  <path d="M320 180 Q350 180 350 200 Q350 220 320 220" fill="none" stroke="#7f1d1d" stroke-width="16" stroke-linecap="round"/>
  <!-- Shine on pot -->
  <ellipse cx="155" cy="200" rx="16" ry="40" fill="white" opacity="0.15" transform="rotate(-20 155 200)"/>
  <!-- Small pan -->
  <ellipse cx="310" cy="310" rx="55" ry="10" fill="#78350f" opacity="0.2"/>
  <path d="M258 275 Q258 320 310 320 Q362 320 362 275 Z" fill="#ea580c"/>
  <ellipse cx="310" cy="275" rx="52" ry="10" fill="#f97316"/>
  <path d="M258 284 Q220 284 210 295 Q205 305 220 308 L258 300" fill="none" stroke="#7f1d1d" stroke-width="10" stroke-linecap="round"/>
  <text x="200" y="388" font-family="Poppins,sans-serif" font-size="18" font-weight="700" fill="#7c2d12" text-anchor="middle">Premium Cookware Set</text>
</svg>""")

# ── Perfume ────────────────────────────────────────────────────────────────────
save("perfume.svg", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400">
  <rect width="400" height="400" fill="#fdf4ff" rx="20"/>
  <!-- Bottle body -->
  <rect x="145" y="150" width="110" height="170" rx="20" fill="#7c3aed"/>
  <rect x="151" y="156" width="98" height="158" rx="16" fill="#6d28d9"/>
  <!-- Label -->
  <rect x="158" y="185" width="84" height="100" rx="8" fill="white" opacity="0.15"/>
  <text x="200" y="218" font-family="serif" font-size="11" fill="white" text-anchor="middle" font-style="italic">Essence</text>
  <text x="200" y="238" font-family="serif" font-size="18" fill="#fde68a" text-anchor="middle" font-weight="bold">NOIR</text>
  <text x="200" y="256" font-family="serif" font-size="8" fill="#e9d5ff" text-anchor="middle">EAU DE PARFUM</text>
  <text x="200" y="270" font-family="serif" font-size="8" fill="#e9d5ff" text-anchor="middle">50 ML</text>
  <!-- Neck -->
  <rect x="178" y="118" width="44" height="36" rx="8" fill="#5b21b6"/>
  <!-- Nozzle -->
  <rect x="186" y="96" width="28" height="26" rx="5" fill="#7c3aed"/>
  <rect x="182" y="100" width="36" height="10" rx="4" fill="#4c1d95"/>
  <!-- Spray -->
  <path d="M218 103 Q240 95 248 103" fill="none" stroke="#c4b5fd" stroke-width="2" stroke-linecap="round" opacity="0.6"/>
  <path d="M218 108 Q245 100 255 110" fill="none" stroke="#c4b5fd" stroke-width="2" stroke-linecap="round" opacity="0.4"/>
  <!-- Highlight -->
  <rect x="228" y="162" width="8" height="90" rx="4" fill="white" opacity="0.2"/>
  <!-- Cap -->
  <rect x="162" y="148" width="76" height="12" rx="4" fill="#4c1d95"/>
  <text x="200" y="375" font-family="Poppins,sans-serif" font-size="20" font-weight="700" fill="#4a044e" text-anchor="middle">Luxury Perfume</text>
</svg>""")

# ── Cosmetics ──────────────────────────────────────────────────────────────────
save("cosmetics.svg", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400">
  <rect width="400" height="400" fill="#fff1f2" rx="20"/>
  <!-- Lipstick -->
  <rect x="235" y="120" width="44" height="120" rx="10" fill="#be123c"/>
  <rect x="241" y="126" width="32" height="108" rx="8" fill="#e11d48"/>
  <rect x="241" y="182" width="32" height="52" rx="6" fill="#9f1239"/>
  <path d="M241 182 Q257 165 273 182" fill="#fb7185"/>
  <!-- Foundation -->
  <rect x="100" y="180" width="100" height="120" rx="14" fill="#c2855a"/>
  <rect x="106" y="186" width="88" height="108" rx="10" fill="#d4926a"/>
  <ellipse cx="150" cy="186" rx="44" ry="10" fill="#e8a87c"/>
  <text x="150" y="240" font-family="sans-serif" font-size="9" fill="white" text-anchor="middle" font-weight="bold">FOUNDATION</text>
  <text x="150" y="255" font-family="sans-serif" font-size="8" fill="#fde8d8" text-anchor="middle">SPF 30 · 30ml</text>
  <!-- Mascara -->
  <rect x="168" y="90" width="26" height="110" rx="8" fill="#0f172a"/>
  <rect x="172" y="94" width="18" height="100" rx="6" fill="#1e293b"/>
  <rect x="172" y="160" width="18" height="40" rx="5" fill="#334155"/>
  <!-- Mascara wand -->
  <rect x="178" y="60" width="8" height="34" rx="3" fill="#475569"/>
  <path d="M174 60 Q182 48 190 60" fill="#0f172a"/>
  <!-- Eye shadow palette -->
  <rect x="100" y="100" width="68" height="68" rx="10" fill="#1e293b"/>
  <rect x="105" y="105" width="58" height="58" rx="8" fill="#292524"/>
  <rect x="108" y="108" width="24" height="24" rx="4" fill="#be185d"/>
  <rect x="136" y="108" width="24" height="24" rx="4" fill="#7c3aed"/>
  <rect x="108" y="136" width="24" height="24" rx="4" fill="#b45309"/>
  <rect x="136" y="136" width="24" height="24" rx="4" fill="#166534"/>
  <text x="200" y="375" font-family="Poppins,sans-serif" font-size="18" font-weight="700" fill="#881337" text-anchor="middle">Cosmetics Collection</text>
</svg>""")

# ── Football ───────────────────────────────────────────────────────────────────
save("football.svg", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400">
  <rect width="400" height="400" fill="#f0fdf4" rx="20"/>
  <circle cx="200" cy="195" r="130" fill="white" stroke="#e5e7eb" stroke-width="2"/>
  <!-- Pentagon patches -->
  <polygon points="200,95 230,118 220,152 180,152 170,118" fill="#1e293b"/>
  <polygon points="200,295 230,272 220,238 180,238 170,272" fill="#1e293b"/>
  <polygon points="102,155 132,155 148,185 128,210 98,200" fill="#1e293b"/>
  <polygon points="298,155 268,155 252,185 272,210 302,200" fill="#1e293b"/>
  <polygon points="118,248 138,218 168,225 175,258 148,272" fill="#1e293b"/>
  <polygon points="282,248 262,218 232,225 225,258 252,272" fill="#1e293b"/>
  <!-- Seam lines -->
  <path d="M200 95 L170 118 M200 95 L230 118" fill="none" stroke="#9ca3af" stroke-width="1.5"/>
  <path d="M200 295 L170 272 M200 295 L230 272" fill="none" stroke="#9ca3af" stroke-width="1.5"/>
  <path d="M102 155 L98 200 M102 155 L132 155" fill="none" stroke="#9ca3af" stroke-width="1.5"/>
  <path d="M298 155 L302 200 M298 155 L268 155" fill="none" stroke="#9ca3af" stroke-width="1.5"/>
  <text x="200" y="375" font-family="Poppins,sans-serif" font-size="22" font-weight="700" fill="#14532d" text-anchor="middle">Premium Football</text>
</svg>""")

# ── Fitness Equipment ──────────────────────────────────────────────────────────
save("fitness.svg", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400">
  <rect width="400" height="400" fill="#fff7ed" rx="20"/>
  <!-- Dumbbell bar -->
  <rect x="120" y="188" width="160" height="24" rx="8" fill="#374151"/>
  <!-- Left weight -->
  <rect x="68" y="155" width="52" height="90" rx="14" fill="#1f2937"/>
  <rect x="74" y="161" width="40" height="78" rx="10" fill="#374151"/>
  <!-- Right weight -->
  <rect x="280" y="155" width="52" height="90" rx="14" fill="#1f2937"/>
  <rect x="286" y="161" width="40" height="78" rx="10" fill="#374151"/>
  <!-- Weight ridges left -->
  <rect x="76" y="175" width="36" height="6" rx="3" fill="#4b5563"/>
  <rect x="76" y="189" width="36" height="6" rx="3" fill="#4b5563"/>
  <rect x="76" y="203" width="36" height="6" rx="3" fill="#4b5563"/>
  <rect x="76" y="217" width="36" height="6" rx="3" fill="#4b5563"/>
  <!-- Weight ridges right -->
  <rect x="288" y="175" width="36" height="6" rx="3" fill="#4b5563"/>
  <rect x="288" y="189" width="36" height="6" rx="3" fill="#4b5563"/>
  <rect x="288" y="203" width="36" height="6" rx="3" fill="#4b5563"/>
  <rect x="288" y="217" width="36" height="6" rx="3" fill="#4b5563"/>
  <!-- Weight labels -->
  <text x="94" y="204" font-family="sans-serif" font-size="10" fill="white" text-anchor="middle" font-weight="bold">10</text>
  <text x="94" y="216" font-family="sans-serif" font-size="8" fill="#9ca3af" text-anchor="middle">KG</text>
  <text x="306" y="204" font-family="sans-serif" font-size="10" fill="white" text-anchor="middle" font-weight="bold">10</text>
  <text x="306" y="216" font-family="sans-serif" font-size="8" fill="#9ca3af" text-anchor="middle">KG</text>
  <!-- Shine -->
  <rect x="122" y="190" width="156" height="6" rx="3" fill="white" opacity="0.15"/>
  <text x="200" y="370" font-family="Poppins,sans-serif" font-size="20" font-weight="700" fill="#7c2d12" text-anchor="middle">Fitness Dumbbell Set</text>
</svg>""")

# ── Default product fallback ───────────────────────────────────────────────────
save("default-product.svg", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400">
  <rect width="400" height="400" fill="#f8fafc" rx="20"/>
  <rect x="100" y="80" width="200" height="200" rx="16" fill="#e2e8f0"/>
  <path d="M140 200 L180 160 L200 185 L225 155 L260 200 Z" fill="#94a3b8"/>
  <circle cx="165" cy="140" r="18" fill="#cbd5e1"/>
  <rect x="110" y="305" width="180" height="14" rx="7" fill="#e2e8f0"/>
  <rect x="140" y="328" width="120" height="10" rx="5" fill="#e2e8f0"/>
  <text x="200" y="380" font-family="Poppins,sans-serif" font-size="18" font-weight="600" fill="#94a3b8" text-anchor="middle">Product Image</text>
</svg>""")

print("\n[SUCCESS] All product images generated in static/images/products/")
print(f"  Total: {len(os.listdir(OUTPUT_DIR))} files")
