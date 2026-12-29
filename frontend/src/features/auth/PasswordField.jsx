import React, { useState } from "react";
import { Eye, EyeOff } from "lucide-react";
import { TextField } from "../../components/ui/TextField.jsx";

export default function PasswordField({ label = "Password", ...props }) {
  const [visible, setVisible] = useState(false);
  return (
    <TextField
      {...props}
      label={label}
      type={visible ? "text" : "password"}
      autoComplete={props.autoComplete || "current-password"}
      trailingSlot={
        <button
          type="button"
          onClick={() => setVisible((v) => !v)}
          aria-label={visible ? "Hide password" : "Show password"}
          className="absolute right-2 top-1/2 -translate-y-1/2 w-8 h-8 flex items-center justify-center rounded-md text-faint hover:text-primary transition-colors"
        >
          {visible ? <EyeOff size={15} /> : <Eye size={15} />}
        </button>
      }
    />
  );
}
