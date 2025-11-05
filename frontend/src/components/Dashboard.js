import React, { useState, useEffect } from 'react';
import { Layout, Menu, Avatar, Button, List } from 'antd';
import { UserOutlined, LogoutOutlined, AudioOutlined, PauseCircleOutlined, StopOutlined } from '@ant-design/icons';
import { useReactMediaRecorder } from 'react-media-recorder';
import axios from 'axios';

const { Header, Sider, Content } = Layout;

const Dashboard = () => {
  const [recordings, setRecordings] = useState([]);
  const [currentRecording, setCurrentRecording] = useState(null);
  const { status, startRecording, stopRecording, pauseRecording, mediaBlobUrl } = useReactMediaRecorder({ audio: true });

  useEffect(() => {
    fetchRecordings();
  }, []);

  const fetchRecordings = async () => {
    const token = localStorage.getItem('token');
    const response = await axios.get('http://localhost:8000/recordings/', {
      headers: { Authorization: `Bearer ${token}` },
    });
    setRecordings(response.data);
  };

  const handleStartRecording = async () => {
    const token = localStorage.getItem('token');
    const response = await axios.post('http://localhost:8000/recordings/', {}, {
      headers: { Authorization: `Bearer ${token}` },
    });
    setCurrentRecording(response.data);
    startRecording();
  };

  const handleStopRecording = async () => {
    stopRecording();
    const token = localStorage.getItem('token');
    const audioBlob = await fetch(mediaBlobUrl).then((res) => res.blob());
    const formData = new FormData();
    formData.append('audio_chunk', audioBlob, 'chunk_0.webm');
    formData.append('chunk_index', 0);

    await axios.post(`http://localhost:8000/recordings/${currentRecording.id}/chunks`, formData, {
      headers: {
        Authorization: `Bearer ${token}`,
        'Content-Type': 'multipart/form-data',
      },
    });

    await axios.post(`http://localhost:8000/recordings/${currentRecording.id}/finish`, {}, {
      headers: { Authorization: `Bearer ${token}` },
    });

    setCurrentRecording(null);
    fetchRecordings();
  };

  const handleLogout = () => {
    localStorage.removeItem('token');
    window.location.href = '/';
  };

  return (
    <Layout style={{ minHeight: '100vh' }}>
      <Header style={{ display: 'flex', justifyContent: 'space-between' }}>
        <div style={{ color: 'white' }}>Audio Transcription Service</div>
        <Menu theme="dark" mode="horizontal">
          <Menu.SubMenu key="sub1" icon={<Avatar icon={<UserOutlined />} />}>
            <Menu.Item key="logout" icon={<LogoutOutlined />} onClick={handleLogout}>
              Logout
            </Menu.Item>
          </Menu.SubMenu>
        </Menu>
      </Header>
      <Layout>
        <Sider width={200} theme="light">
          <List
            header={<div>Recordings</div>}
            bordered
            dataSource={recordings}
            renderItem={(item) => (
              <List.Item>
                {item.id}
              </List.Item>
            )}
          />
        </Sider>
        <Layout style={{ padding: '0 24px 24px' }}>
          <Content
            style={{
              padding: 24,
              margin: 0,
              minHeight: 280,
              background: '#fff',
              textAlign: 'center',
            }}
          >
            {status === 'recording' ? (
              <div>
                <AudioOutlined style={{ fontSize: '48px', color: 'red' }} />
                <p>Recording...</p>
                <Button onClick={pauseRecording} icon={<PauseCircleOutlined />}>Pause</Button>
                <Button onClick={handleStopRecording} icon={<StopOutlined />}>End Recording</Button>
              </div>
            ) : (
              <Button onClick={handleStartRecording} icon={<AudioOutlined />} size="large">
                Record
              </Button>
            )}
          </Content>
        </Layout>
      </Layout>
    </Layout>
  );
};

export default Dashboard;
