import React, { useState } from "react";
import API, { setAuthHeader } from "../api/api";

export default function Login(){
  const [email,setEmail] = useState("");
  const [password,setPassword] = useState("");
  const [error,setError] = useState("");

  const submit = async (e) => {
    e.preventDefault();
    try{
      const res = await API.post("/auth/login", {email, password});
      const token = res.data.access_token;
      const user = res.data.user;
      localStorage.setItem("token", token);
      localStorage.setItem("user", JSON.stringify(user));
      setAuthHeader(token);
      window.location.href = `/${user.role}`;
    }catch(err){
      setError(err.response?.data?.msg || "Login failed");
    }
  };

  return (
    <div style={{maxWidth:420, margin:"40px auto"}}>
      <h2>Login</h2>
      <form onSubmit={submit}>
        <div>
          <label>Email</label><br/>
          <input value={email} onChange={e=>setEmail(e.target.value)} />
        </div>
        <div>
          <label>Password</label><br/>
          <input type="password" value={password} onChange={e=>setPassword(e.target.value)} />
        </div>
        <button type="submit">Login</button>
      </form>
      {error && <p style={{color:"red"}}>{error}</p>}
    </div>
  );
}
