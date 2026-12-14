/* Vellum shared multi-page shell interactions:
   - Native <dialog> trial signup flow (repairs live site's broken Start Free Trial / Get Started no-ops)
   - Native <dialog> interactive walkthrough (replaces live site's Rickroll Watch Demo modal)
   - Contact Sales form validation & confirmation state
*/
(function () {
  function injectDialogs() {
    if (document.getElementById("trialDialog")) return;
    const host = document.createElement("div");
    host.innerHTML = `
      <dialog class="vellum-dialog" id="trialDialog" aria-labelledby="trialTitle">
        <div class="dialog-head">
          <h2 id="trialTitle">Start 14-day trial</h2>
          <button class="dialog-close" type="button" data-close-dialog aria-label="Close dialog">Esc</button>
        </div>
        <form id="trialForm">
          <div class="field">
            <label for="trialPlan">Plan</label>
            <select id="trialPlan" name="plan">
              <option value="Starter ($29 / mo)">Starter — $29 / mo</option>
              <option value="Studio ($79 / mo)">Studio — $79 / mo</option>
            </select>
          </div>
          <div class="field">
            <label for="trialEmail">Work email</label>
            <input id="trialEmail" name="email" type="email" required placeholder="you@studio.com" autocomplete="email" />
          </div>
          <div class="form-actions">
            <button class="seal-btn" type="submit">Create workspace</button>
            <a class="ghost-btn" href="contact.html">Need Custom?</a>
          </div>
          <div class="form-status" id="trialStatus" role="status" aria-live="polite" hidden></div>
        </form>
      </dialog>

      <dialog class="vellum-dialog" id="walkthroughDialog" aria-labelledby="walkTitle">
        <div class="dialog-head">
          <h2 id="walkTitle">Three-minute walkthrough</h2>
          <button class="dialog-close" type="button" data-close-dialog aria-label="Close dialog">Esc</button>
        </div>
        <div class="walkthrough-steps">
          <div class="walkthrough-step">
            <strong>1. Paste a rough thought</strong>
            <p>Write the facts in shorthand—no greetings, no formatting, no pressure.</p>
          </div>
          <div class="walkthrough-step">
            <strong>2. Shift the register</strong>
            <p>Switch between Brief, Warm, Formal, and Clear without turning your voice into generic corporate filler.</p>
          </div>
          <div class="walkthrough-step">
            <strong>3. Send with zero storage</strong>
            <p>Copy straight into your mail client. Drafts stay encrypted in transit and never enter model training sets.</p>
          </div>
        </div>
        <div class="form-actions">
          <a class="seal-btn" href="redesign.html#desk" data-close-dialog>Try the live Drafting Sheet</a>
          <button class="ghost-btn" type="button" data-open-trial="Starter ($29 / mo)">Start 14-day trial</button>
        </div>
      </dialog>
    `;
    document.body.appendChild(host);
  }

  function wireDialogs() {
    injectDialogs();
    const trialDialog = document.getElementById("trialDialog");
    const walkDialog = document.getElementById("walkthroughDialog");
    const trialPlan = document.getElementById("trialPlan");
    const trialForm = document.getElementById("trialForm");
    const trialStatus = document.getElementById("trialStatus");

    document.addEventListener("click", (event) => {
      const trialTrigger = event.target.closest("[data-open-trial]");
      if (trialTrigger && trialDialog) {
        event.preventDefault();
        if (walkDialog && walkDialog.open) walkDialog.close();
        const plan = trialTrigger.getAttribute("data-open-trial");
        if (plan && trialPlan) {
          for (const opt of trialPlan.options) {
            if (opt.value.toLowerCase().includes(plan.toLowerCase())) {
              trialPlan.value = opt.value;
              break;
            }
          }
        }
        if (trialStatus) trialStatus.hidden = true;
        trialDialog.showModal();
        const emailInput = document.getElementById("trialEmail");
        if (emailInput) emailInput.focus();
        return;
      }

      const walkTrigger = event.target.closest("[data-open-walkthrough]");
      if (walkTrigger && walkDialog) {
        event.preventDefault();
        walkDialog.showModal();
        return;
      }

      const closeTrigger = event.target.closest("[data-close-dialog]");
      if (closeTrigger) {
        const dlg = closeTrigger.closest("dialog");
        if (dlg && dlg.open) dlg.close();
      }
    });

    [trialDialog, walkDialog].forEach((dlg) => {
      if (!dlg) return;
      dlg.addEventListener("click", (e) => {
        if (e.target === dlg) dlg.close();
      });
    });

    if (trialForm && trialStatus) {
      trialForm.addEventListener("submit", (e) => {
        e.preventDefault();
        const email = (document.getElementById("trialEmail")?.value || "").trim();
        const plan = trialPlan ? trialPlan.value : "Starter";
        trialStatus.textContent = `Workspace reserved for ${email} on ${plan}. No card charged for 14 days.`;
        trialStatus.hidden = false;
      });
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", wireDialogs);
  } else {
    wireDialogs();
  }
})();
