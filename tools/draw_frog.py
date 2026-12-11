"""Draw the cover illustration (a frog reading in an armchair) as SVG, one per edition palette.

Regenerate the PNGs in mag/art/ after editing:
    python tools/draw_frog.py            # writes tools/frog-<edition>.svg
    then render each SVG to a 1600x1600 transparent PNG (any SVG renderer, e.g. a browser,
    rsvg-convert or Inkscape) and save it as mag/art/frog-<edition>.png.
The style and composition follow a public-domain 1907 children's book cover: a figure reading
in a wingback armchair before a large circle, feet on a tasselled footstool.
"""
import sys

PALETTES = {
    "magazine": dict(circle="#B24A2E", chair="#8FA8AC", chair_dark="#5F7A80", jacket="#3B4C55", trim="#E9A23B", trouser="#E9A23B", fringe="#C98A2B", ink="#1C1A17", frog="#7FA35A", frog_dark="#55773A", belly="#D9E3B0", paper="#F6F1E7", book="#9DB3B6", page="#FBF7EE"),
    "bookclub": dict(circle="#D6AC50", chair="#9DB3B6", chair_dark="#6C878C", jacket="#2E3D45", trim="#E9A23B", trouser="#E9A23B", fringe="#B88A2E", ink="#111111", frog="#86AA5E", frog_dark="#55773A", belly="#DCE6B6", paper="#F6F1E7", book="#B9C9CB", page="#FBF7EE"),
    "journal": dict(circle="#8A3A54", chair="#93A7B8", chair_dark="#5E728A", jacket="#1D2B4A", trim="#D9A04A", trouser="#D9A04A", fringe="#B9853A", ink="#14141C", frog="#7FA35A", frog_dark="#55773A", belly="#D9E3B0", paper="#ECE5D6", book="#A9B9C8", page="#FBF7EE"),
}

def svg(p):
    s = 7  # outline width
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000" width="1000" height="1000">
<defs>
  <pattern id="quilt" width="26" height="26" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
    <rect width="26" height="26" fill="{p['trim']}"/>
    <path d="M0 0H26M0 0V26" stroke="{p['paper']}" stroke-width="4"/>
  </pattern>
  <pattern id="stripe" width="22" height="22" patternUnits="userSpaceOnUse" patternTransform="rotate(20)">
    <rect width="22" height="22" fill="{p['page']}"/>
    <rect width="11" height="22" fill="{p['trouser']}"/>
  </pattern>
  <pattern id="damask" width="40" height="40" patternUnits="userSpaceOnUse">
    <rect width="40" height="40" fill="{p['trim']}"/>
    <path d="M8 20c6-10 18-10 24 0c-6 10-18 10-24 0z" fill="{p['page']}" opacity=".85"/>
  </pattern>
  <pattern id="weave" width="14" height="14" patternUnits="userSpaceOnUse">
    <rect width="14" height="14" fill="{p['chair_dark']}"/>
    <circle cx="7" cy="7" r="2.4" fill="{p['ink']}" opacity=".55"/>
  </pattern>
</defs>
<g stroke="{p['ink']}" stroke-width="{s}" stroke-linejoin="round" stroke-linecap="round">
  <!-- sun -->
  <circle cx="540" cy="440" r="330" fill="{p['circle']}" stroke="none"/>

  <!-- chair back and wing -->
  <path d="M600 300 C640 250 760 240 800 300 L815 640 L600 660 Z" fill="{p['chair']}"/>
  <path d="M628 320 C660 290 750 285 775 320 L785 610 L630 625 Z" fill="url(#weave)" stroke-width="4"/>
  <!-- rolled arm (front) -->
  <path d="M470 560 C470 520 520 505 560 515 L800 540 C840 545 850 600 820 615 L520 640 C480 640 470 600 470 560Z" fill="{p['chair']}"/>
  <ellipse cx="808" cy="578" rx="34" ry="40" fill="{p['chair']}"/>
  <ellipse cx="808" cy="578" rx="15" ry="18" fill="{p['trim']}"/>
  <!-- seat front + fringe -->
  <path d="M470 640 L830 615 L840 800 L470 820 Z" fill="{p['chair']}"/>
  <path d="M490 700 L820 680 M490 740 L825 722" stroke-width="5"/>
  <rect x="470" y="760" width="372" height="40" fill="url(#weave)" stroke-width="5" transform="rotate(-3 650 780)"/>
  <path d="M472 820 {"".join(f"L{480+i*24} {848 - i*1.3} L{492+i*24} {820 - i*1.3} " for i in range(15))} L842 800" fill="{p['fringe']}" stroke-width="4"/>
  <!-- claw feet -->
  <path d="M480 840 c-20 20 -20 45 5 50 h40 c15-5 15-25 0-40z" fill="{p['fringe']}"/>
  <path d="M795 825 c-15 20 -12 45 10 50 h40 c15-8 10-30 -5-45z" fill="{p['fringe']}"/>

  <!-- footstool -->
  <path d="M150 820 C200 780 420 790 470 820 C430 860 200 870 150 820Z" fill="url(#damask)"/>
  <path d="M150 820 C200 840 420 850 470 820 L470 845 C420 880 200 880 150 845Z" fill="{p['chair_dark']}"/>
  <path d="M150 820 l-22 34 l18 4 z M470 820 l24 34 l-18 4z M160 845 l-12 40 l16 2z M460 848 l14 38 l-16 2z" fill="{p['fringe']}" stroke-width="4"/>

  <!-- back leg (tucked) -->
  <path d="M560 660 C520 690 480 720 440 735 L455 770 C510 760 570 730 600 700 Z" fill="url(#stripe)"/>
  <!-- crossed front leg: thigh to knee, shin down to footstool -->
  <path d="M540 610 C470 625 400 650 360 660 C330 668 330 710 360 715 C410 712 490 695 560 690 Z" fill="url(#stripe)"/>
  <path d="M360 660 C330 690 310 740 300 790 L335 795 C350 750 370 715 395 690 Z" fill="url(#stripe)"/>
  <!-- webbed foot -->
  <path d="M300 788 C270 800 240 808 230 818 C255 822 270 815 282 812 C268 826 262 834 266 840 C285 834 300 820 312 812 C318 826 322 834 332 836 C338 820 340 805 336 795 Z" fill="{p['frog']}"/>

  <!-- jacket body -->
  <path d="M520 400 C590 390 640 430 650 500 L660 640 C620 660 560 665 520 650 C495 600 485 520 500 450 Z" fill="{p['jacket']}"/>
  <!-- quilted shawl lapel -->
  <path d="M515 410 C540 400 560 405 575 415 C560 470 548 540 552 640 L525 645 C505 580 500 490 515 410Z" fill="url(#quilt)"/>
  <!-- cuff and sleeve -->
  <path d="M610 470 C600 520 560 560 490 590 L470 560 C520 535 560 500 575 455 Z" fill="{p['jacket']}"/>
  <path d="M492 590 L468 560 L448 572 L470 604 Z" fill="url(#quilt)" stroke-width="5"/>

  <!-- book, held open at an angle -->
  <path d="M300 470 L420 450 L455 620 L330 650 Z" fill="{p['book']}"/>
  <path d="M310 478 L415 460 L446 612 L336 638 Z" fill="{p['page']}" stroke-width="4"/>
  <path d="M332 505 L408 492 M337 530 L413 517 M342 555 L418 542 M347 580 L423 567 M352 605 L428 592" stroke-width="3" opacity=".7"/>
  <path d="M420 450 L455 620 L470 610 L438 448 Z" fill="{p['chair_dark']}" stroke-width="4"/>
  <!-- hands -->
  <path d="M452 560 c-10 -6 -22 -4 -26 6 c8 -2 14 0 16 6 c-10 0 -16 6 -14 14 c8 -6 16 -6 22 -2 c-4 8 -2 16 6 18 c2 -10 8 -16 16 -18z" fill="{p['frog']}" stroke-width="4"/>
  <path d="M300 520 c-14 -2 -22 8 -20 18 c6 -6 12 -6 16 -2 c-10 4 -12 14 -8 20 c6 -8 14 -10 20 -6 c-4 8 0 16 8 16 c0 -10 4 -18 10 -22z" fill="{p['frog']}" stroke-width="4"/>
  <path d="M325 545 C360 560 410 570 470 560" fill="none" stroke-width="0"/>

  <!-- bow tie -->
  <path d="M520 400 l-24 -14 l2 32 z M520 400 l26 -10 l-6 30 z" fill="{p['trim']}" stroke-width="4"/>

  <!-- head: wide frog head looking down-left at the book -->
  <path d="M440 330 C440 270 500 240 560 250 C620 258 650 300 640 350 C632 395 590 415 530 412 C470 410 440 380 440 330Z" fill="{p['frog']}"/>
  <path d="M452 350 C480 392 560 404 620 378 C600 405 560 414 520 410 C480 406 456 385 452 350Z" fill="{p['belly']}" stroke-width="4"/>
  <!-- eye bulges -->
  <circle cx="495" cy="262" r="36" fill="{p['frog']}"/>
  <circle cx="580" cy="258" r="34" fill="{p['frog']}"/>
  <circle cx="490" cy="265" r="18" fill="{p['page']}" stroke-width="4"/>
  <circle cx="575" cy="262" r="17" fill="{p['page']}" stroke-width="4"/>
  <circle cx="483" cy="272" r="8" fill="{p['ink']}" stroke="none"/>
  <circle cx="568" cy="269" r="8" fill="{p['ink']}" stroke="none"/>
  <!-- spectacles -->
  <circle cx="490" cy="265" r="26" fill="none" stroke-width="4"/>
  <circle cx="575" cy="262" r="25" fill="none" stroke-width="4"/>
  <path d="M516 262 Q532 254 550 261 M601 260 L640 290" fill="none" stroke-width="4"/>
  <!-- mouth and nostril, spots -->
  <path d="M452 340 C490 362 560 368 620 345" fill="none" stroke-width="5"/>
  <circle cx="462" cy="318" r="3" fill="{p['ink']}" stroke="none"/>
  <circle cx="600" cy="320" r="9" fill="{p['frog_dark']}" stroke="none"/>
  <circle cx="618" cy="300" r="6" fill="{p['frog_dark']}" stroke="none"/>
</g>
</svg>'''

if __name__ == "__main__":
    for name, p in PALETTES.items():
        open(f"tools/frog-{name}.svg", "w").write(svg(p))
