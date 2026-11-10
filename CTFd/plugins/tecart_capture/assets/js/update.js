/*
  Skrip editor admin untuk tipe TECART.

  Core hanya mengenal scoring static / linear / logarithmic: ia menyembunyikan
  Initial / Decay / Minimum untuk static dan menampilkannya untuk dua lainnya.
  Untuk "snapshot" core tidak melakukan apa-apa, jadi tampilannya diatur di
  sini. Handler core tetap berjalan untuk tiga mode bawaan.
*/
CTFd.plugin.run((_CTFd) => {
  const $ = _CTFd.lib.$;
  const md = _CTFd.lib.markdown();

  const DEFAULTS = { initial: 500, decay: 50, minimum: 100 };

  const syncSnapshot = () => {
    if ($(".chal-function").val() !== "snapshot") {
      return;
    }
    ["initial", "decay", "minimum"].forEach((key) => {
      const input = $(".chal-" + key);
      input.closest(".form-group").show();
      // Core melepas atribut `name` saat static; kembalikan agar ikut terkirim.
      input.attr("name", input.data("original-name") || key);
      const saved = input.data("saved-value");
      if (!input.val()) {
        input.val(saved || DEFAULTS[key]);
      }
      input.prop("required", true);
    });
    // `value` tidak dipakai: poin dikunci per solve (challenges.value = 0).
    $(".chal-value").prop("disabled", true).prop("required", false);
  };

  $(".chal-function").on("change", syncSnapshot);
  syncSnapshot();
});
