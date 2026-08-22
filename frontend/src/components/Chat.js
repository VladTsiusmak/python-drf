import {useEffect, useRef, useState} from "react";
import {socketService} from "../services/socketService";

const Chat = () => {
    const [room, setRoom] = useState(null);
    const [socketClient, setSocketClient] = useState(null);
    const [messages, setMessages] = useState([]);

    const roomInput = useRef();

    useEffect(() => {
        let client;

        if (room) {
            socketInit(room).then(socket => {
                client = socket;
                setSocketClient(socket);
            });
        }

        return () => {
            if (client) {
                console.log("Closing socket");

                if (
                    client.readyState === WebSocket.OPEN ||
                    client.readyState === WebSocket.CONNECTING
                ) {
                    client.close();
                }
            }
        };
    }, [room]);


    const socketInit = async (room) => {
        const {chat} = await socketService();

        const client = await chat(room);

        client.onopen = () => {
            console.log("chat socket connected");
        };

        client.onmessage = ({data}) => {
            const response = JSON.parse(data);

            console.log("WebSocket response:", response);

            // DELETE
            if (response.action === "delete_message") {
                setMessages(prevState =>
                    prevState.filter(
                        message => message.id !== response.id
                    )
                );

                return;
            }

            // UPDATE
            if (response.action === "update_message") {
                setMessages(prevState =>
                    prevState.map(message =>
                        message.id === response.id
                            ? {
                                ...message,
                                message: response.message
                            }
                            : message
                    )
                );

                return;
            }

            // CREATE
            const {message, user, id} = response;

            // Перевіряємо, щоб не додавати дублікати
            setMessages(prevState => {
                const exists = prevState.some(
                    item => item.id === id
                );

                if (exists) {
                    return prevState;
                }

                return [
                    ...prevState,
                    {
                        id,
                        user,
                        message
                    }
                ];
            });
        };

        client.onerror = error => {
            console.error("WebSocket error:", error);
        };

        client.onclose = event => {
            console.log("chat socket disconnected");
            console.log("close code:", event.code);
            console.log("close reason:", event.reason);

            setSocketClient(null);
        };

        return client;
    };


    const roomHandler = () => {
        const roomValue = roomInput.current.value.trim();

        if (!roomValue) {
            return;
        }

        setRoom(roomValue);
    };


    const handleEnterKey = e => {
        if (e.key !== "Enter") {
            return;
        }

        const message = e.target.value.trim();

        if (!message) {
            return;
        }

        if (
            !socketClient ||
            socketClient.readyState !== WebSocket.OPEN
        ) {
            console.error(
                "WebSocket is not connected. State:",
                socketClient?.readyState
            );

            return;
        }

        socketClient.send(
            JSON.stringify({
                data: message,
                action: "send_message",
                request_id: new Date().getTime()
            })
        );

        e.target.value = "";
    };


    const updateMessage = (id, message) => {
        const newMessage = prompt(
            "Введіть новий текст повідомлення:",
            message
        );

        if (!newMessage?.trim()) {
            return;
        }

        if (
            !socketClient ||
            socketClient.readyState !== WebSocket.OPEN
        ) {
            console.error("WebSocket is not connected");

            return;
        }

        socketClient.send(
            JSON.stringify({
                data: newMessage.trim(),
                action: "update_message",
                request_id: id
            })
        );
    };


    const deleteMessage = id => {
        if (
            !socketClient ||
            socketClient.readyState !== WebSocket.OPEN
        ) {
            console.error("WebSocket is not connected");

            return;
        }

        socketClient.send(
            JSON.stringify({
                data: id,
                action: "delete_message",
                request_id: new Date().getTime()
            })
        );
    };


    return (
        <div>
            {
                !room
                    ?
                    <div>
                        <input
                            type="text"
                            ref={roomInput}
                            placeholder="Введіть назву кімнати"
                            onKeyDown={e => {
                                if (e.key === "Enter") {
                                    roomHandler();
                                }
                            }}
                        />

                        <button onClick={roomHandler}>
                            Go to room
                        </button>
                    </div>
                    :
                    <div>
                        <h3>
                            Room: {room}
                        </h3>

                        <div>
                            {
                                messages.map(msg =>
                                    <div key={msg.id}>
                                        <span>
                                            {msg.user}: {msg.message}
                                        </span>

                                        <button
                                            onClick={() =>
                                                updateMessage(
                                                    msg.id,
                                                    msg.message
                                                )
                                            }
                                        >
                                            Edit
                                        </button>

                                        <button
                                            onClick={() =>
                                                deleteMessage(msg.id)
                                            }
                                        >
                                            Delete
                                        </button>
                                    </div>
                                )
                            }
                        </div>

                        <input
                            type="text"
                            onKeyDown={handleEnterKey}
                            placeholder="Введіть повідомлення..."
                            disabled={
                                !socketClient ||
                                socketClient.readyState !== WebSocket.OPEN
                            }
                        />
                    </div>
            }
        </div>
    );
};

export {Chat};