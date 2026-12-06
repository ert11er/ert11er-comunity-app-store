### Automatic Ripping Machine (ARM)

[Automatic Ripping Machine](https://b3n.org/automatic-ripping-machine) fully automates Blu-ray, DVD and audio disc ripping. Insert a disc and ARM detects its type, rips it using MakeMKV or HandBrake, transcodes if needed, and sends notifications.

- App ID: rt11er-automatic-ripping-machine
- Upstream version: latest
- Opens at: http://umbrel.local:8080
- RAM: 2 GB minimum, 4 GB recommended

This package runs the utomaticrippingmachine/automatic-ripping-machine:latest Docker container with a Python Flask UI for job management and disc ripping configuration. The first account created becomes the admin and can configure optical drives, ripper settings, and notification channels.

- **Optical drives required**: This app needs one or more Blu-ray, DVD, or CD drives to function. Without drives, the app runs but cannot detect or rip discs.
- **Udev configuration**: Proper disc detection in headless/server environments requires proper udev rules.
- **First account is always admin**: The first account created on a fresh install automatically becomes the admin. Only the admin can manage drive configurations, app updates, and backup/restore functions.
- **Ripper settings**: Configure MakeMKV or HandBrake ripping preferences, quality presets, and transcoding options.
- **Notifications**: Set up IFTTT, Pushbullet, Slack, Discord, or other notification channels for ripping completion events.
- **Disc type detection**: ARM automatically detects whether a disc is audio (CD), video (Movie/TV), or data, and rips accordingly.
- **Backup preservation**: Always preserve your config volume when upgrading or migrating. Loss of config data means ripping settings and notification channels cannot be recovered.

`	ext
umbrel-app-store.yml        # store metadata

