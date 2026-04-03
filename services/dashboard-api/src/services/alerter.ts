import nodemailer from "nodemailer";

const transporter = nodemailer.createTransport({
  host: process.env.SMTP_HOST || "smtp.gmail.com",
  port: parseInt(process.env.SMTP_PORT || "587"),
  secure: false,
  auth: {
    user: process.env.SMTP_USER,
    pass: process.env.SMTP_PASS,
  },
});

export async function sendAlertEmail(
  botName: string,
  errorType: string,
  message: string
) {
  const mailOptions = {
    from: process.env.SMTP_USER,
    to: process.env.ALERT_EMAIL_TO,
    subject: `[AI Bot Alert] ${botName} - ${errorType}`,
    text: `Bot: ${botName}\nError: ${errorType}\nMessage: ${message}\nTime: ${new Date().toISOString()}`,
  };

  await transporter.sendMail(mailOptions);
}