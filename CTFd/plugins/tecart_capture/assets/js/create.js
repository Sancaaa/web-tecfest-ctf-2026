/*
  Skrip form "Create Challenge" TECART.

  Core memuat berkas ini lewat `$.getScript` setelah HTML form dimasukkan ke
  halaman, lalu mengirim form sebagai JSON ke /api/v1/challenges. Kontrol yang
  `disabled` tidak ikut terkirim, jadi cukup mengaktifkan field sesuai mode:

    snapshot -> Initial / Decay / Minimum (Value tidak dikirim)
    static   -> Value (Initial / Decay / Minimum tidak dikirim)
*/
CTFd.plugin.run((_CTFd) => {
  const $ = _CTFd.lib.$;
  const md = _CTFd.lib.markdown();

  const root = $("#create-chal-entry-div");

  const sync = () => {
    const snapshot = root.find(".tecart-function").val() === "snapshot";

    root.find(".tecart-snapshot-fields").toggle(snapshot);
    root.find(".tecart-function-help-snapshot").toggle(snapshot);
    root
      .find(".tecart-initial, .tecart-decay, .tecart-minimum")
      .prop("disabled", !snapshot)
      .prop("required", snapshot);

    root.find(".tecart-static-fields").toggle(!snapshot);
    root
      .find(".tecart-value")
      .prop("disabled", snapshot)
      .prop("required", !snapshot);
  };

  root.find(".tecart-function").on("change", sync);
  sync();
});
