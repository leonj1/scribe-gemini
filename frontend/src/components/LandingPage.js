import React from 'react';
import { Button } from 'antd';

const LandingPage = () => {
  const handleLogin = () => {
    window.location.href = 'http://localhost:8000/auth/google/login';
  };

  return (
    <div style={{ textAlign: 'center', paddingTop: '100px' }}>
      <h1>Audio Transcription Service</h1>
      <p>Securely and efficiently record and transcribe your patient notes.</p>
      <Button type="primary" onClick={handleLogin}>
        Login with Google
      </Button>
    </div>
  );
};

export default LandingPage;
