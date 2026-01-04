import os
import socket

import urllib.request
import urllib.parse
import urllib.error
import logging
from pathlib import Path
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException
from time import sleep
from _datetime import datetime
from selenium import webdriver


logger = logging.getLogger('recover_iv_world')

class ImageContentsGetter:

    def __init__(self):
        self.jpeg_path = 'img_temp'

        service = Service(executable_path='C:/myapp/chromedriver.exe')
        # service = Service(executable_path='C:/Program Files (x86)/Google/Chrome/Application/chrome.exe')
        options = webdriver.ChromeOptions()
        options.add_experimental_option("debuggerAddress", "127.0.0.1:9222")
        self.driver = webdriver.Chrome(service=service, options=options)
        self.opener = urllib.request.build_opener()
        self.opener.addheaders = [('User-Agent',
                                   'Mozilla/5.0 (Windows NT 6.1; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/36.0.1941.0 Safari/537.36')]
        urllib.request.install_opener(self.opener)

    def download_thumbnails(self, links):

        arr_dl_files = []
        more_dl_files = []
        for link in links:
            # <a style="color: blue; font-size: 40px; text-decoration: underline; cursor: pointer;" class="continue">Continue to your image</a>
            try:
                self.driver.get(link)

                try:
                    # pixhost
                    # continue_element = driver.find_element_by_class_name('continue')
                    # continue_element = driver.find_element(By.CLASS_NAME, 'continue')
                    continue_element = self.driver.find_element(By.CLASS_NAME, 'continue')
                    if not continue_element:
                        continue_element.click()
                        sleep(3)
                except NoSuchElementException as err:
                    # logger.error(f'pxhost NoSuchElementException {link}')
                    # logger.error(err)
                    pass
                    now_date = datetime.now().strftime('%Y%m%d%H%M%S')
                    # error_page_pathname = os.path.join('log', f'local_html_get_info_error_page_{now_date}.html')
                    # with open(error_page_pathname, 'w', encoding='UTF-8') as fp_error_page:
                    #     fp_error_page.write(driver.page_source)

                    # logger.error(driver.page_source)
                # driver.close()  # 遷移先のウィンドウを閉じる。特に必要なければ記述の必要なし

                all_handles = self.driver.window_handles

                for idx, win in enumerate(all_handles):
                    if idx != 0:
                        self.driver.switch_to.window(self.driver.window_handles[idx])
                    current_url = self.driver.current_url
                    logger.debug('current url {}'.format(self.driver.current_url))
                    if 'https://pixhost.to/' in current_url:
                        logger.debug(f'  pixhost.to win {win}')
                        self.driver.switch_to.window(win)
                        dl_filename = self.__download_image(self.driver, link)
                        arr_dl_files.append(dl_filename)
                        break

                # for idx, win in enumerate(all_handles):
                #     driver.switch_to.window(win)
                #     driver.close()

            except Exception as err:
                # self.logger.error(traceback.print_exc())
                logger.error(err)
                try:
                    dl_filename = self.__download_image(self.driver, link)
                    pathname = os.path.join(self.jpeg_path, dl_filename)
                    p_pathname = Path(pathname)
                    p_size = p_pathname.stat().st_size
                    if p_pathname.is_file():
                        logger.debug('  dl except {} {}'.format(dl_filename, p_pathname.stat().st_size))
                    else:
                        logger.error('  not dl except {}'.format(dl_filename))

                    if p_size <= 1000:
                        more_dl_files.append(link)
                        logger.debug('  one more dl {} {}'.format(dl_filename, p_pathname.stat().st_size))
                    else:
                        arr_dl_files.append(dl_filename)
                    # break

                except:
                    logger.error(f'  except thumbnail file 404 not found {link}')

        logger.error('one more {}'.format(more_dl_files))
        for more_link in more_dl_files:
            self.driver.get(more_link)

            # <a style="color: blue; font-size: 40px; text-decoration: underline; cursor: pointer;" class="continue">Continue to your image</a>
            try:
                # driver.find_element_by_class_name('continue').click()
                self.driver.find_element(By.CLASS_NAME, 'continue').click()
                sleep(1)

                self.driver.switch_to.window(self.driver.window_handles[1])
                # driver.close()  # 遷移先のウィンドウを閉じる。特に必要なければ記述の必要なし

                all_handles = self.driver.window_handles

                for win in all_handles:
                    logger.debug('  more win {}'.format(win))
                    self.driver.switch_to.window(win)
                    dl_filename = self.__download_image(self.driver, more_link)
                    arr_dl_files.append(dl_filename)
                    # break

            except:
                try:
                    dl_filename = self.__download_image(self.driver, more_link)
                    pathname = os.path.join(self.jpeg_path, dl_filename)
                    p_pathname = Path(pathname)
                    p_size = p_pathname.stat().st_size
                    if p_pathname.is_file():
                        logger.debug('  more dl except {} {}'.format(dl_filename, p_pathname.stat().st_size))
                    else:
                        logger.error('  more not dl except {}'.format(dl_filename))

                    if p_size <= 1000:
                        more_dl_files.append(link)
                        logger.debug('  more one more dl {} {}'.format(dl_filename, p_pathname.stat().st_size))
                    else:
                        arr_dl_files.append(dl_filename)
                    # break

                except:
                    logger.error('  more except thumbnail file 404 not found'.format(link))
                    more_dl_files.append(link)

        is_download = True

        for filename in arr_dl_files:
            pathname = os.path.join(self.jpeg_path, filename)
            if not os.path.exists(pathname):
                is_download = False
                break

        dl_filenames = ''
        if is_download:
            dl_filenames = ' '.join(arr_dl_files)

        return dl_filenames

    def __download_image(self, driver, link):

        thumbnail_url = ''
        try:
            # image_id = driver.find_element_by_id('image')
            image_id = driver.find_element(By.ID, 'image')
        except NoSuchElementException:
            # image_id = driver.find_element_by_tag_name('img')
            image_id = driver.find_element(By.TAG_NAME, 'img')

        if image_id is not None:
            thumbnail_url = image_id.get_attribute('src')

        filename = link[link.rfind("/") + 1:]
        pathname = os.path.join(self.jpeg_path, filename)
        if os.path.isfile(pathname):
            # now_date = datetime.now().strftime('%Y-%m-%d-%H%M%S')
            # pathname = os.path.join(self.store_path, now_date + '_' + filename)
            pathname = os.path.join(self.jpeg_path, filename)
        try:
            sleep(2)
            # urllib.request.urlretrieve(thumbnail_url, pathname)
            data = urllib.request.urlopen(thumbnail_url, timeout=10).read()
            logger.info(f'  urlopen {link}   {pathname}')
            with open(pathname, mode="wb") as f:
                f.write(data)
        except socket.timeout as err:
            # self.slack_api.post('collect_jav 263L timeout error {}'.format(thumbnail_url), '@javscraping')
            logger.error('socket.timeout download_image')
            logger.error(err)

        return filename

