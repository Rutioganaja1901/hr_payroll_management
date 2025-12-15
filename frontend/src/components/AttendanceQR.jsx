import React from "react";
import API from "../api/api";

/*
  This component assumes employee will scan a QR shown by admin for themselves.
  For demo we simply send their stored token to backend to check-in.
*/

export default function AttendanceQR({user}){
  const doCheckin = async () => {
    // in a real QR flow the QR contains the token. Here we assume user.qr_token isn't available on frontend,
    // so admin would share QR image with token. For demo, we'll ask backend to fetch user's token? Alternatively,
    // call an endpoint you design to return token for a user with proper auth.
    try{
      // We'll fetch employees to find token (not secure, but demo)
      const res = await API.get("/employees/");
      const found = res.data.find(x=>x.email===user.email);
      if(!found || !found.qr_token){
        alert("No QR token found. Admin must create employee QR token.");
        return;
      }
      const token = found.qr_token;
      const r = await API.post("/attendance/qr-checkin", {token});
      alert(r.data.msg);
    }catch(e){ console.error(e); alert("error"); }
  };

  return (
    <div>
      <button onClick={doCheckin}>Check-in with QR (demo)</button>
      <p>Real implementation: use html5-qrcode on page to scan a QR which encodes the token and then call backend.</p>
    </div>
  );
}
