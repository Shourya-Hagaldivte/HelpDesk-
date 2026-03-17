import { useEffect, useRef } from 'react'

const defaultUrl = import.meta.env.VITE_WS_URL || 'ws://localhost:8000/ws/tickets'

export function useTicketSocket(onMessage) {
  const socketRef = useRef(null)
  const intervalRef = useRef(null)

  useEffect(() => {
    let isMounted = true

    const connect = () => {
      const socket = new WebSocket(defaultUrl)
      socketRef.current = socket

      socket.onmessage = (event) => {
        try {
          const payload = JSON.parse(event.data)
          onMessage?.(payload)
        } catch (error) {
          console.error('Invalid WebSocket payload', error)
        }
      }

      socket.onopen = () => {
        intervalRef.current = window.setInterval(() => {
          if (socket.readyState === WebSocket.OPEN) {
            socket.send('ping')
          }
        }, 25000)
      }

      socket.onclose = () => {
        if (intervalRef.current) {
          window.clearInterval(intervalRef.current)
        }
        if (isMounted) {
          window.setTimeout(connect, 2000)
        }
      }
    }

    connect()

    return () => {
      isMounted = false
      if (intervalRef.current) {
        window.clearInterval(intervalRef.current)
      }
      if (socketRef.current) {
        socketRef.current.close()
      }
    }
  }, [onMessage])
}
