path_footer = "CTFd/themes/tecart/templates/components/footer.html"
with open(path_footer, "w", encoding="utf-8") as f:
    f.write("""{#
  TECART — Footer sederhana & rapi.
  - Strip pagar, rumput, dan tanah (footer-strip.png) mengalir penuh sebagai latar footer.
  - Teks kredensial ditempatkan langsung di atas gambar pada area tanah dengan visibilitas kontras tinggi:
      * Organized by Cybersecurity TecArt
      * Powered by CTFd · © 2026 TECART. All rights reserved.
#}
<footer class="site-footer">
  <div
      class="site-footer__ground"
      style="background-image: url('{{ url_for('views.themes_beta', theme='tecart', path='img/footer-strip.png') }}');"
  >
    <div class="container site-footer__container">
      <div class="site-footer__credits">
        <p class="site-footer__org">
          {% trans %}Organized by Cybersecurity TecArt{% endtrans %}
        </p>
        <p class="site-footer__powered">
          {% trans %}Powered by{% endtrans %}
          <a href="https://ctfd.io" target="_blank" rel="noopener">CTFd</a>
          &middot; &copy; {{ current_year }} TECART. {% trans %}All rights reserved.{% endtrans %}
        </p>
      </div>
    </div>
  </div>
</footer>
""")
print("Updated components/footer.html")
