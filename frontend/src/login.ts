import "./style.css";
import { submitLogin } from "./login-form";

const form = document.querySelector<HTMLFormElement>("#login-form")!;
const errorMessage = document.querySelector<HTMLParagraphElement>("#login-error")!;

form.addEventListener("submit", (event) => {
  event.preventDefault();
  errorMessage.textContent = "";

  const data = new FormData(form);
  const username = String(data.get("username") ?? "");
  const password = String(data.get("password") ?? "");

  void submitLogin(username, password).then((result) => {
    if (!result.ok) {
      errorMessage.textContent = result.error;
    }
  });
});
